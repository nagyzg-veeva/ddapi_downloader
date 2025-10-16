# DDAPI Downloader

## Install dependencies

The script requires the ```requests``` module 

```python
pip install requests
```

## Configuration

In the ```ddapi_config.py``` file, populate the ```VAULT_HOSTNAME``` and ```VAULT_SESSION_ID```


## Example Usage:
    $ python ddapi_downloader.py
    269646-20251015-0000-F--full_directdata--2025-10-15T00:00Z
    269646-20251016-0000-F--full_directdata--2025-10-16T00:00Z  
    Which file do you want to download? : 269646-20251016-0000-F--full_directdata--2025-10-16T00:00Z
    Downloading. Please be patient...
    269646-20251016-0000-F.001 downloaded...
    269646-20251016-0000-F.002 downloaded...
    269646-20251016-0000-F
    Found 2 parts. Starting combination...
    Appending: 269646-20251016-0000-F.tar.gz.001
    Appending: 269646-20251016-0000-F.tar.gz.002
    Success! All parts have been combined into '269646-20251016-0000-F.tar.gz'