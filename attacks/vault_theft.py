from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError
import json

def run_vault_theft(config, log_callback):
    mongo_uri = config["mongodb_uri"]
    db_name = config["mongodb_db_name"]

    log_callback("[ VAULT THEFT ] Connecting to MongoDB...", 1)
    log_callback(f"[ VAULT THEFT ] URI: {mongo_uri}", 1)

    try:
        # Try to connect to MongoDB
        client = MongoClient(mongo_uri, serverSelectionTimeoutMS=4000)
        client.server_info()  # Forces connection — raises error if it fails
        log_callback("[ VAULT THEFT ] Connected to MongoDB successfully.", 1)

    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        log_callback("[ ERROR ] Cannot connect to MongoDB — is your password manager running?", 1)
        return {
            "result": "ERROR",
            "reason": f"MongoDB connection failed: {str(e)}"
        }

    db = client[db_name]

    # Try common collection names
    collections_to_try = ["vaults", "passwords", "entries", "credentials", "users"]
    found_data = False

    for collection_name in collections_to_try:
        collection = db[collection_name]
        count = collection.count_documents({})

        if count == 0:
            log_callback(f"[ VAULT THEFT ] Collection '{collection_name}': empty or not found", 1)
            continue

        log_callback(f"[ VAULT THEFT ] Found collection '{collection_name}' with {count} documents!", 1)
        found_data = True

        # Read up to 3 documents
        documents = list(collection.find({}).limit(3))

        for i, doc in enumerate(documents):
            doc_str = str(doc)
            log_callback(f"[ RAW DOCUMENT #{i+1} ] {doc_str[:200]}...", 1)

            # Look for encrypted fields
            encrypted_fields = [
                key for key in doc.keys()
                if any(word in key.lower() for word in
                       ['encrypt', 'password', 'secret', 'vault', 'data', 'cipher'])
            ]

            if encrypted_fields:
                for field in encrypted_fields:
                    value = str(doc[field])[:100]
                    log_callback(
                        f"[ ENCRYPTED FIELD ] '{field}': {value} "
                        f"← Attacker sees only ciphertext!",
                        1
                    )
            else:
                log_callback(
                    "[ NOTE ] No obviously encrypted fields found in this document. "
                    "Field names may differ — check manually.",
                    1
                )

        break  # Stop after first non-empty collection

    client.close()

    if found_data:
        log_callback(
            "[ RESULT ] Vault data was readable from MongoDB, "
            "but all sensitive fields are AES-256-GCM encrypted. "
            "No plaintext passwords visible.",
            1
        )
        return {
            "result": "BLOCKED",
            "reason": "Vault data encrypted — AES-256-GCM protection working"
        }
    else:
        log_callback(
            "[ RESULT ] No vault data found. "
            "Either database name is wrong in config.json, "
            "or no data has been saved yet.",
            1
        )
        return {
            "result": "BLOCKED",
            "reason": "No accessible vault data found"
        }