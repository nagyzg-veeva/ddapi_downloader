"""
Veeva Vault Direct Data API Downloader Utility

This module provides functionality to list, download, and combine Veeva Vault Direct Data files.
It interacts with the Veeva Vault Direct Data API to manage data extracts and their file parts.

Key Features:
- List available Direct Data files from Veeva Vault
- Download individual file parts
- Combine multipart files into complete archives
- Filter extracts by type (full vs incremental)

Usage:
    Run this script directly to interactively list and download files,
    or import the functions for programmatic use.

Dependencies:
    - requests: For HTTP API calls
    - os: For file operations
    - glob: For file pattern matching
    - ddapi_config: For Vault connection configuration

Configuration:
    Update ddapi_config.py with your Vault hostname and session ID.
"""

import requests
import os
import glob
import pprint
import ddapi_config as config

def get_direct_data_file_list(file_type: str) -> dict:
    """
    Retrieve the list of available Direct Data files from Veeva Vault.
    
    Makes an API call to Veeva Vault to get metadata about available Direct Data extracts.
    Filters the results based on the FULL_EXTRACTS_ONLY configuration setting.
    
    Returns:
        dict: A dictionary where keys are formatted file names and values are
              filepart_details lists containing metadata about file parts.
              Returns empty dict if the API call fails or no files match filters.
              
    Raises:
        requests.RequestException: If the HTTP request to Veeva Vault fails
        KeyError: If the API response doesn't contain expected fields
        
    Example:
        >>> files = get_direct_data_file_list()
        >>> print(files.keys())
        dict_keys(['StudyData--full_directdata--2024-01-15T12:00:00Z', ...])
    """
    
    api_endpoint = f"https://{config.VAULT_HOSTNAME}/api/{config.VAULT_API_VERSION}/services/directdata/files"
    
    request_headers = {
            "Authorization": config.VAULT_SESSION_ID,
            "Accept": "application/json",
        }
        
    r = requests.get(url=api_endpoint, headers=request_headers)
    response = r.json()
    retval = []
    if response['responseStatus'] == 'SUCCESS':
        
        retval = {}
        
        for record in response['data']:
            
            if file_type == "I" and record['extract_type'] == 'incremental_directdata':
                
                date = record['stop_time'].split('T')[0]
                if not date in retval:
                    retval.update({date: []})
                
                retval.get(date).append({
                    record.get('name'): record.get('filepart_details')
                })
            
            
            if file_type == "F" and record['extract_type'] == 'full_directdata':
                file = f'{record['name']}--{record['extract_type']}--{record['stop_time']}'
                retval.update({
                file: record.get('filepart_details')
            })
              
    return retval


def get_file(filepart_details: list) -> None:
    """
    Download individual file parts from Veeva Vault Direct Data API.
    
    Iterates through the list of file part details and downloads each part
    to the local filesystem. Each file part is saved with its original filename.
    
    Args:
        filepart_details (list): List of dictionaries containing file part metadata.
            Each dictionary should contain:
            - 'name': The unique identifier for the file part in Veeva Vault
            - 'filename': The local filename to save the part as
            
    Returns:
        None: Files are written directly to disk
        
    Raises:
        requests.RequestException: If any HTTP request fails during download
        IOError: If there are issues writing files to disk
        
    Example:
        >>> file_parts = [{'name': 'part1', 'filename': 'data.tar.gz.001'}, ...]
        >>> get_file(file_parts)
        Downloading. Please be patient...
        data.tar.gz.001 downloaded...
    """
    
    print("Downloading. Please be patient...")
    
    request_headers = {
        "Authorization": config.VAULT_SESSION_ID,
        "Accept": "application/json",
    }
    
    for filepart in filepart_details:
        
        
        api_endpoint = f"https://{config.VAULT_HOSTNAME}/api/{config.VAULT_API_VERSION}/services/directdata/files/{filepart['name']}"
        r = requests.get(url=api_endpoint, headers=request_headers)
        with open(filepart['filename'], 'wb') as f:
            f.write(r.content)
            
        print(f"{filepart['filename']} downloaded...")
        
        
        
def combine_multipart(extract_name: str) -> None:
    """
    Combine multiple file parts into a single archive file.
    
    Takes the first file part's name to determine the base filename pattern,
    then combines all matching part files into a single .tar.gz archive.
    
    Args:
        extract_name (str): The extract name used to generate the file pattern.
            Typically the first element of filepart_details list.
            
    Returns:
        None: The combined file is written to disk
        
    Raises:
        IOError: If there are issues reading or writing files during combination
        
    Example:
        >>> file_parts = [{'name': 'StudyData.tar.gz.001', 'filename': 'StudyData.tar.gz.001'}, ...]
        >>> combine_multipart(file_parts)
        StudyData
        Found 3 parts. Starting combination...
        Appending: StudyData.tar.gz.001
        Appending: StudyData.tar.gz.002
        Appending: StudyData.tar.gz.003
        Success! All parts have been combined into 'StudyData.tar.gz'
    """
    
    name = extract_name[0]['name'].split('.')[0]
    output_file = f"{name}.tar.gz"
    pattern = f"{name}.tar.gz.*"
    
    
    print(name)
    
    parts = sorted(glob.glob(pattern))
    
    print(f"Found {len(parts)} parts. Starting combination...")
    
    try:
        # Open the output file in write-binary mode
        with open(output_file, 'wb') as outfile:
            # Iterate through each part file
            for part_filename in parts:
                print(f"Appending: {os.path.basename(part_filename)}")
                # Open the part file in read-binary mode
                with open(part_filename, 'rb') as infile:
                    # Read and write in chunks to conserve memory
                    while True:
                        chunk = infile.read(1024 * 1024) # Read in 1MB chunks
                        if not chunk:
                            break # End of file
                        outfile.write(chunk)

        print(f"Success! All parts have been combined into '{output_file}'")
        print(f"Deleting file parts...")
        
        for part_filename in parts:
            if os.path.exists(part_filename):
                os.remove(part_filename)
                print(f"Successfully deleted {part_filename}")
        

    except IOError as e:
        print(f"Error: An I/O error occurred: {e}")
        
        

if __name__ == '__main__':
    """
    Main execution block for interactive file download.
    
    When run directly, this script:
    1. Lists all available Direct Data files
    2. Prompts the user to select a file to download
    3. Downloads all file parts for the selected file
    4. Combines the file parts into a single archive
    
    Example Usage:
        $ python ddapi_downloader.py
        269646-20251015-0000-F--full_directdata--2025-10-15T00:00Z
        269646-20251016-0000-F--full_directdata--2025-10-16T00:00Z  
        
        ------------------------------
        Which file do you want to download? : 269646-20251016-0000-F--full_directdata--2025-10-16T00:00Z
        Downloading. Please be patient...
        269646-20251016-0000-F.001 downloaded...
        269646-20251016-0000-F.002 downloaded...
        269646-20251016-0000-F
        Found 2 parts. Starting combination...
        Appending: 269646-20251016-0000-F.tar.gz.001
        Appending: 269646-20251016-0000-F.tar.gz.002
        Success! All parts have been combined into '269646-20251016-0000-F.tar.gz'
    """
    
    file_type = ""
    
    while file_type != 'I' and file_type != 'F':
        file_type = input ("\n------------------------------\nWhat file do you wnat to download? Full (F) | Incremental (I): ")
    
    results = get_direct_data_file_list(file_type)
    for file in results.keys():
        print(file)
        
    file_to_download = input("\n------------------------------\nWhich file do you want to download? : ")
    
    
    if file_type == 'F':
        download_result = get_file(results.get(file_to_download))
        combine_multipart(results.get(file_to_download))
        

    if file_type == 'I':
        files_to_date = results.get(file_to_download)
        
        for increment in files_to_date:
            for filename in increment.values():
            
                pprint.pp(filename)
            
                download_result = get_file(filename)
                combine_multipart(filename)