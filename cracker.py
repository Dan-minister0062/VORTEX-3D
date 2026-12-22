import hashlib
import time

def crack_hash(target_hash, wordlist_file, hash_type='md5'):
    """
    Attempts to crack a target hash using a dictionary attack.
    Supported hash_types: md5, sha256, sha1
    """
    print(f"🔍 Starting audit for target hash: {target_hash}")
    print(f"📖 Using wordlist: {wordlist_file}")
    print(f"⚙️  Hashing algorithm: {hash_type.upper()}")
    print("-" * 50)

    start_time = time.time()
    attempts = 0

    try:
        with open(wordlist_file, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                word = line.strip()
                attempts += 1
                
                # Create the hash of the word based on the chosen algorithm
                if hash_type == 'md5':
                    hashed_word = hashlib.md5(word.encode()).hexdigest()
                elif hash_type == 'sha256':
                    hashed_word = hashlib.sha256(word.encode()).hexdigest()
                elif hash_type == 'sha1':
                    hashed_word = hashlib.sha1(word.encode()).hexdigest()
                else:
                    print("❌ Unsupported hash type.")
                    return

                # Check if it matches
                if hashed_word == target_hash:
                    end_time = time.time()
                    time_taken = round(end_time - start_time, 2)
                    print(f"\n✅ PASSWORD FOUND!")
                    print(f"🔑 The password is: '{word}'")
                    print(f"⏱️  Time taken: {time_taken} seconds")
                    print(f"📊 Total attempts: {attempts}")
                    return True
    except FileNotFoundError:
        print(f"❌ Error: The wordlist file '{wordlist_file}' was not found.")
        return False

    # If the loop finishes and no match is found
    print("\n❌ Password not found in the wordlist.")
    return False

if __name__ == "__main__":
    # Let's create a test hash for the password "letmein" using MD5
    # The MD5 hash of "letmein" is: 0d107d09f5bbe40cade3de5c71e9e9b7
    test_hash = "0d107d09f5bbe40cade3de5c71e9e9b7"
    
    # Run the cracker
    crack_hash(test_hash, "wordlist.txt", "md5")
