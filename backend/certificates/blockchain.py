import json
from web3 import Web3
from django.conf import settings

CERTIFICATE_ABI = [
    {
        "anonymous": False,
        "inputs": [
            {"indexed": False, "internalType": "string", "name": "certificateId", "type": "string"},
            {"indexed": False, "internalType": "string", "name": "studentName", "type": "string"},
            {"indexed": False, "internalType": "string", "name": "degreeType", "type": "string"}
        ],
        "name": "CertificateIssued",
        "type": "event"
    },
    {
        "inputs": [
            {"internalType": "string", "name": "_certificateId", "type": "string"},
            {"internalType": "string", "name": "_studentName", "type": "string"},
            {"internalType": "string", "name": "_degreeType", "type": "string"},
            {"internalType": "string", "name": "_issueDate", "type": "string"},
            {"internalType": "string", "name": "_institution", "type": "string"},
            {"internalType": "string", "name": "_metadataURI", "type": "string"}
        ],
        "name": "issueCertificate",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "string", "name": "_certificateId", "type": "string"}
        ],
        "name": "getCertificate",
        "outputs": [
            {"internalType": "string", "name": "studentName", "type": "string"},
            {"internalType": "string", "name": "degreeType", "type": "string"},
            {"internalType": "string", "name": "issueDate", "type": "string"},
            {"internalType": "string", "name": "institution", "type": "string"},
            {"internalType": "string", "name": "metadataURI", "type": "string"},
            {"internalType": "bool", "name": "exists", "type": "bool"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]


class BlockchainService:
    def __init__(self):
        self.w3 = Web3(Web3.HTTPProvider(settings.GANACHE_RPC_URL))
        if not self.w3.is_connected():
            raise Exception("Cannot connect to Ganache. Is Ganache running on port 7545?")

        print("✅ Connected to Ganache")
        print(f"Available accounts: {self.w3.eth.accounts}")

        self.contract_address = None
        self.abi = CERTIFICATE_ABI
        self.contract = None
        self.private_key = "0x3da534048b9935d9c94648b9f69fbb2c4096a9c9fb37869cef05a4b7c4bdea00"

    def deploy_contract(self):
        import solcx
        from pathlib import Path

        contract_path = Path(__file__).parent.parent.parent / "contracts" / "Certificate.sol"
        with open(contract_path, 'r') as f:
            source = f.read()

        try:
            installed = solcx.get_installed_solc_versions()
            if not installed:
                solcx.install_solc('0.8.0')
                installed = solcx.get_installed_solc_versions()

            version = installed[-1]
            compiled = solcx.compile_source(source, solc_version=version, output_values=['abi', 'bin'])
            contract_interface = compiled['<stdin>:Certificate']
            self.bytecode = contract_interface['bin']
            self.abi = contract_interface['abi']

        except Exception as e:
            raise Exception(f"Compilation failed: {e}")

        deployer_address = self.w3.eth.accounts[0]

        contract = self.w3.eth.contract(abi=self.abi, bytecode=self.bytecode)

        transaction = contract.constructor().build_transaction({
            'from': deployer_address,
            'nonce': self.w3.eth.get_transaction_count(deployer_address),
            'gas': 3000000,
            'gasPrice': self.w3.eth.gas_price,
            'chainId': settings.GANACHE_CHAIN_ID
        })

        signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)
        tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)
        tx_receipt = self.w3.eth.get_transaction_receipt(tx_hash)

        self.contract_address = tx_receipt['contractAddress']
        self.contract = self.w3.eth.contract(address=self.contract_address, abi=self.abi)

        with open('contract_address.txt', 'w') as f:
            f.write(self.contract_address)
        with open('contract_abi.json', 'w') as f:
            json.dump(self.abi, f)

        print(f"✅ Contract deployed at: {self.contract_address}")
        return self.contract_address

    def load_contract(self):
        try:
            with open('contract_address.txt', 'r') as f:
                self.contract_address = f.read().strip()

            self.contract = self.w3.eth.contract(
                address=self.contract_address,
                abi=self.abi
            )
            print(f"✅ Contract loaded at: {self.contract_address}")
        except FileNotFoundError:
            raise Exception("contract_address.txt not found. Run deploy.py first!")

    def issue_certificate(self, certificate_id, student_name, degree_type, issue_date, institution, metadata_uri=""):
        if not self.contract:
            self.load_contract()

        admin_address = self.w3.eth.accounts[0]
        print(f"Using admin address: {admin_address}")

        try:
            print(f"Issuing certificate: {certificate_id}")

            transaction = self.contract.functions.issueCertificate(
                certificate_id,
                student_name,
                degree_type,
                issue_date,
                institution,
                metadata_uri
            ).build_transaction({
                'from': admin_address,
                'nonce': self.w3.eth.get_transaction_count(admin_address),
                'gas': 3000000,
                'gasPrice': self.w3.eth.gas_price,
                'chainId': settings.GANACHE_CHAIN_ID
            })

            print("Transaction built, signing...")
            signed_txn = self.w3.eth.account.sign_transaction(transaction, self.private_key)

            print("Sending transaction...")
            tx_hash = self.w3.eth.send_raw_transaction(signed_txn.raw_transaction)

            print(f"✅ Transaction sent: {tx_hash.hex()}")
            return tx_hash.hex()

        except Exception as e:
            print(f"❌ Blockchain error: {str(e)}")
            raise Exception(f"Blockchain error: {str(e)}")

    def get_certificate(self, certificate_id):
        if not self.contract:
            self.load_contract()

        try:
            result = self.contract.functions.getCertificate(certificate_id).call()
            return {
                'student_name': result[0],
                'degree_type': result[1],
                'issue_date': result[2],
                'institution': result[3],
                'metadata_uri': result[4],
                'exists': result[5]
            }
        except Exception as e:
            raise Exception(f"Blockchain error: {str(e)}")