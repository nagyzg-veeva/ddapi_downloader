"""
Veeva Vault Direct Data API Configuration

This module contains configuration settings for connecting to the Veeva Vault Direct Data API.
Update the VAULT_HOSTNAME and VAULT_SESSION_ID with your specific Vault credentials.

"""

# Set up Vault connection parameters

# Vault hostname for your Veeva Vault instance
# Format: 'your-domain.veevavault.com'
VAULT_HOSTNAME = ''

# Vault session ID for authentication
VAULT_SESSION_ID = ''

# Vault API version - typically doesn't need to be changed
# Format: 'vXX.X' where XX.X is the API version
VAULT_API_VERSION = 'v25.2'

# Filter setting for extract types
# When True: Only download full_directdata extracts
# When False: Download all extract types (full and incremental)
FULL_EXTRACTS_ONLY = True