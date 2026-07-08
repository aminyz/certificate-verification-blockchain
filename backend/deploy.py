import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from certificates.blockchain import BlockchainService

bs = BlockchainService()
address = bs.deploy_contract()
print(f"Contract deployed at: {address}")