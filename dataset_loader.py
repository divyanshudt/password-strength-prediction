import pandas as pd
import numpy as np
import requests
import os
from tqdm import tqdm
import zipfile
import io
import random

class PasswordDatasetLoader:
    
    def __init__(self, data_dir='datasets'):
        self.data_dir = data_dir
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
    
    def download_file(self, url, filename):
        filepath = os.path.join(self.data_dir, filename)
        
        if os.path.exists(filepath):
            print(f"{filename} already exists. Skipping download.")
            return filepath
        
        print(f"Downloading {filename}...")
        response = requests.get(url, stream=True)
        total_size = int(response.headers.get('content-length', 0))
        
        with open(filepath, 'wb') as f, tqdm(
            total=total_size,
            unit='B',
            unit_scale=True,
            unit_divisor=1024,
        ) as pbar:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
                pbar.update(len(chunk))
        
        print(f"Downloaded to {filepath}")
        return filepath
    
    def load_rockyou_dataset(self, max_samples=100000):
        print("\n=== Loading RockYou Dataset ===")
        
        url = "https://github.com/brannondorsey/naive-hashcat/releases/download/data/rockyou.txt"
        filename = "rockyou.txt"
        
        try:
            filepath = self.download_file(url, filename)
        except:
            print("Failed to download RockYou dataset. Using local file if available.")
            filepath = os.path.join(self.data_dir, filename)
            if not os.path.exists(filepath):
                print("RockYou dataset not found. Skipping.")
                return []
        passwords = []
        with open(filepath, 'r', encoding='latin-1', errors='ignore') as f:
            for i, line in enumerate(f):
                if i >= max_samples:
                    break
                pwd = line.strip()
                if pwd and len(pwd) > 0:
                    passwords.append(pwd)
        
        print(f"Loaded {len(passwords)} passwords from RockYou dataset")
        return passwords
    
    def load_common_passwords(self, max_samples=50000):
        print("\n=== Loading Common Passwords Dataset ===")
        
        url = "https://raw.githubusercontent.com/danielmiessler/SecLists/master/Passwords/Common-Credentials/10-million-password-list-top-1000000.txt"
        filename = "common-passwords.txt"
        
        try:
            filepath = self.download_file(url, filename)
        except:
            print("Failed to download common passwords. Using local file if available.")
            filepath = os.path.join(self.data_dir, filename)
            if not os.path.exists(filepath):
                print("Common passwords dataset not found. Skipping.")
                return []
        
       
        passwords = []
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            for i, line in enumerate(f):
                if i >= max_samples:
                    break
                pwd = line.strip()
                if pwd and len(pwd) > 0:
                    passwords.append(pwd)
        
        print(f"Loaded {len(passwords)} common passwords")
        return passwords
    
    
    
    def label_passwords(self, passwords, strategy='rule-based'):
        print(f"\n=== Labeling passwords using {strategy} strategy ===")
        
        labeled_data = []
        
        for pwd in tqdm(passwords, desc="Labeling passwords"):
            if strategy == 'rule-based':
                strength = self._rule_based_labeling(pwd)
            elif strategy == 'length-based':
                strength = self._length_based_labeling(pwd)
            else:
                strength = 0
            
            labeled_data.append((pwd, strength))
        
    
        strengths = [s for _, s in labeled_data]
        print("\nStrength distribution:")
        for i in range(5):
            count = strengths.count(i)
            percentage = (count / len(strengths)) * 100 if strengths else 0
            print(f"  Level {i}: {count} ({percentage:.1f}%)")
        
        return labeled_data
    
    def _rule_based_labeling(self, password):
        """Rule-based password strength labeling"""
        length = len(password)
        has_lower = any(c.islower() for c in password)
        has_upper = any(c.isupper() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_special = any(not c.isalnum() for c in password)
        
        char_types = sum([has_lower, has_upper, has_digit, has_special])
        
        
        common_patterns = ['password', '123456', 'qwerty', 'admin', 'letmein']
        has_common = any(pattern in password.lower() for pattern in common_patterns)
        
        if length < 6 or has_common:
            return 0        
        if length < 8 or char_types < 2:
            return 1
        
        
        if length < 10 or char_types < 3:
            return 2
        
        
        if length < 12 or char_types < 4:
            return 3                    
        
        return 4
    
    def _length_based_labeling(self, password):
        """Simple length-based labeling"""
        length = len(password)
        
        if length < 6:
            return 0
        elif length < 8:
            return 1
        elif length < 10:
            return 2
        elif length < 12:
            return 3
        else:
            return 4
    
    def balance_dataset(self, labeled_data, samples_per_class=10000):
        """Balance dataset to have equal samples per class"""
        print(f"\n=== Balancing dataset to {samples_per_class} samples per class ===")
        
        by_strength = {i: [] for i in range(5)}
        for pwd, strength in labeled_data:
            by_strength[strength].append((pwd, strength))
        
       
        balanced_data = []
        for strength in range(5):
            available = len(by_strength[strength])
            if available >= samples_per_class:
                
                indices = np.random.choice(available, samples_per_class, replace=False)
                sampled = [by_strength[strength][i] for i in indices]
            else:
                sampled = by_strength[strength] * (samples_per_class // available + 1)
                sampled = sampled[:samples_per_class]
            
            balanced_data.extend(sampled)
            print(f"  Level {strength}: {len(sampled)} samples")
        
        
        np.random.shuffle(balanced_data)
        
        print(f"\nTotal balanced samples: {len(balanced_data)}")
        return balanced_data
    
    def generate_strong_passwords(self, count=10000):
        """Generate synthetic strong passwords for training"""
        print(f"\n=== Generating {count} strong passwords ===")
        
        import string
        
        passwords = []
        
       
        lowercase = string.ascii_lowercase
        uppercase = string.ascii_uppercase
        digits = string.digits
        special = '!@#$%^&*()_+-=[]{}|;:,.<>?'
        
        for _ in range(count):
            length = random.randint(12, 20)
            
            
            pwd_chars = [
                random.choice(lowercase),
                random.choice(uppercase),
                random.choice(digits),
                random.choice(special)
            ]
            
            
            all_chars = lowercase + uppercase + digits + special
            pwd_chars.extend(random.choices(all_chars, k=length-4))
            
            random.shuffle(pwd_chars)
            password = ''.join(pwd_chars)
            
            passwords.append(password)
        
        print(f"Generated {len(passwords)} strong passwords")
        return passwords
    
    def create_comprehensive_dataset(self, 
                                    use_rockyou=True,
                                    use_common=True,
                                    use_kaggle=True,
                                    generate_strong=True,
                                    balance=True):
        """
        Create a comprehensive dataset from all sources
        """
        print("\n" + "="*70)
        print("CREATING COMPREHENSIVE PASSWORD DATASET")
        print("="*70)
        
        all_data = []
        
        
        if use_rockyou:
            rockyou_passwords = self.load_rockyou_dataset(max_samples=50000)
            if rockyou_passwords:
                labeled_rockyou = self.label_passwords(rockyou_passwords, 'rule-based')
                all_data.extend(labeled_rockyou)
        
       
        if use_common:
            common_passwords = self.load_common_passwords(max_samples=30000)
            if common_passwords:
                labeled_common = self.label_passwords(common_passwords, 'rule-based')
                all_data.extend(labeled_common)
        
        
        if use_kaggle:
            kaggle_data = self.load_kaggle_dataset()
            if kaggle_data:
                mapped_kaggle = []
                for pwd, strength in kaggle_data:
                    if strength == 0:
                        new_strength = random.choice([0, 1])
                    elif strength == 1:
                        new_strength = 2
                    else:
                        new_strength = random.choice([3, 4])
                    mapped_kaggle.append((pwd, new_strength))
                all_data.extend(mapped_kaggle)
        
        
        if generate_strong:
            strong_passwords = self.generate_strong_passwords(count=10000)
            labeled_strong = [(pwd, random.choice([3, 4])) for pwd in strong_passwords]
            all_data.extend(labeled_strong)
        
        print(f"\n=== Dataset Summary ===")
        print(f"Total samples collected: {len(all_data)}")
        
        
        if balance and len(all_data) > 0:
            all_data = self.balance_dataset(all_data, samples_per_class=8000)
        
        
        print("\nRemoving duplicates...")
        unique_data = list(set(all_data))
        print(f"Unique samples: {len(unique_data)} (removed {len(all_data) - len(unique_data)} duplicates)")
        
        
        print("\nFiltering invalid passwords...")
        valid_data = [(pwd, s) for pwd, s in unique_data if self._is_valid_password(pwd)]
        print(f"Valid samples: {len(valid_data)} (removed {len(unique_data) - len(valid_data)} invalid)")
        
        return valid_data
    
    def _is_valid_password(self, password):
        if not password or len(password) < 3 or len(password) > 50:
            return False
        
        try:
            password.encode('ascii')
        except UnicodeEncodeError:
            return False
        
        return True
    
    def save_dataset(self, data, filename='password_dataset.csv'):
        filepath = os.path.join(self.data_dir, filename)
        
        df = pd.DataFrame(data, columns=['password', 'strength'])
        df.to_csv(filepath, index=False)
        
        print(f"\nDataset saved to {filepath}")
        print(f"Total samples: {len(df)}")
        
        return filepath
    
    def load_saved_dataset(self, filename='password_dataset.csv'):
        filepath = os.path.join(self.data_dir, filename)
        
        if not os.path.exists(filepath):
            print(f"Dataset file {filepath} not found")
            return []
        
        df = pd.read_csv(filepath)
        data = [(row['password'], row['strength']) for _, row in df.iterrows()]
        
        print(f"Loaded {len(data)} samples from {filepath}")
        return data


class DatasetAnalyzer:
    
    @staticmethod
    def analyze_dataset(data):
        print("\n" + "="*70)
        print("DATASET ANALYSIS")
        print("="*70)
        
        passwords = [pwd for pwd, _ in data]
        strengths = [s for _, s in data]
        
        print(f"\nTotal Samples: {len(data)}")
        
       
        print("\n--- Strength Distribution ---")
        strength_labels = ['Very Weak', 'Weak', 'Moderate', 'Strong', 'Very Strong']
        for i in range(5):
            count = strengths.count(i)
            percentage = (count / len(strengths)) * 100 if strengths else 0
            print(f"{strength_labels[i]:12} (Level {i}): {count:6} ({percentage:5.1f}%)")
        
        
        print("\n--- Password Length Statistics ---")
        lengths = [len(pwd) for pwd in passwords]
        print(f"Min length: {min(lengths)}")
        print(f"Max length: {max(lengths)}")
        print(f"Mean length: {np.mean(lengths):.2f}")
        print(f"Median length: {np.median(lengths):.2f}")
        
        
        print("\n--- Average Length by Strength ---")
        for i in range(5):
            pwd_subset = [pwd for pwd, s in data if s == i]
            if pwd_subset:
                avg_len = np.mean([len(pwd) for pwd in pwd_subset])
                print(f"{strength_labels[i]:12}: {avg_len:.2f} characters")
        
       
        print("\n--- Character Type Usage ---")
        has_lower = sum(1 for pwd in passwords if any(c.islower() for c in pwd))
        has_upper = sum(1 for pwd in passwords if any(c.isupper() for c in pwd))
        has_digit = sum(1 for pwd in passwords if any(c.isdigit() for c in pwd))
        has_special = sum(1 for pwd in passwords if any(not c.isalnum() for c in pwd))
        
        total = len(passwords)
        print(f"Contains lowercase: {has_lower} ({has_lower/total*100:.1f}%)")
        print(f"Contains uppercase: {has_upper} ({has_upper/total*100:.1f}%)")
        print(f"Contains digits:    {has_digit} ({has_digit/total*100:.1f}%)")
        print(f"Contains special:   {has_special} ({has_special/total*100:.1f}%)")
        
        
        print("\n--- Top 10 Most Common Passwords ---")
        from collections import Counter
        pwd_counts = Counter(passwords)
        for pwd, count in pwd_counts.most_common(10):
            print(f"{pwd:20} : {count} occurrences")
        
        print("\n" + "="*70)


def main():
    """Main function to load and process datasets"""
    
    loader = PasswordDatasetLoader(data_dir='datasets')
    
    print("\nChoose dataset creation method:")
    print("1. Load from all sources (recommended)")
    print("2. Load from specific sources")
    print("3. Load previously saved dataset")
    
    choice = input("\nEnter choice (1-3): ").strip()
    
    if choice == '1':
        data = loader.create_comprehensive_dataset(
            use_rockyou=True,
            use_common=True,
            use_kaggle=True,
            generate_strong=True,
            balance=True
        )
    
    elif choice == '2':
        use_rockyou = input("Load RockYou dataset? (y/n): ").lower() == 'y'
        use_common = input("Load common passwords? (y/n): ").lower() == 'y'
        use_kaggle = input("Load Kaggle dataset? (y/n): ").lower() == 'y'
        generate_strong = input("Generate strong passwords? (y/n): ").lower() == 'y'
        balance = input("Balance dataset? (y/n): ").lower() == 'y'
        
        data = loader.create_comprehensive_dataset(
            use_rockyou=use_rockyou,
            use_common=use_common,
            use_kaggle=use_kaggle,
            generate_strong=generate_strong,
            balance=balance
        )
    
    elif choice == '3':
        filename = input("Enter filename (default: password_dataset.csv): ").strip()
        if not filename:
            filename = 'password_dataset.csv'
        data = loader.load_saved_dataset(filename)
    
    else:
        print("Invalid choice. Exiting.")
        return
    
    if not data:
        print("No data loaded. Exiting.")
        return
    
    analyzer = DatasetAnalyzer()
    analyzer.analyze_dataset(data)
    
    save = input("\nSave dataset to CSV? (y/n): ").lower()
    if save == 'y':
        filename = input("Enter filename (default: password_dataset.csv): ").strip()
        if not filename:
            filename = 'password_dataset.csv'
        loader.save_dataset(data, filename)
    
    print("\n" + "="*70)
    print("DATASET PREPARATION COMPLETE!")
    print("="*70)


if __name__ == '__main__':
    main()