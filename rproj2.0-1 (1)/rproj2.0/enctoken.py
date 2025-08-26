from cryptography.fernet import Fernet

# Use the generated key (or hardcode it if needed)
key = Fernet.generate_key()  # You can replace this with an existing key
fernet = Fernet(key)

data = b"MTQwODQ1NjY5NjMwODgzMDMxOA.GUDBxk.L3Zn2POrMHf7ppR2EfKk7mHTPp0PrkgLeJ7ykg"

# Encrypt the data
encrypted_data = fernet.encrypt(data)


print(f'encKeyBot = {key}')
print(f'botToken = b"{encrypted_data.decode()}"')

