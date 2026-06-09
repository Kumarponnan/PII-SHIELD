import json

file_path = r"c:\Users\kumar\project\adaptiveintelligent\datasets\cleaned_repository_pii_train.json"

with open(file_path, 'r', encoding='utf-8') as f:
    head = f.read(2000)
    print("First 2000 chars:")
    print(head)
