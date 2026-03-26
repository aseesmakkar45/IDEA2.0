import pandas as pd
import os
import numpy as np

def split_dataset(input_file, train_file, test_file, chunk_size=100000, test_size=0.2):
    print(f"Splitting {input_file} into 80/20...")
    
    if os.path.exists(train_file): os.remove(train_file)
    if os.path.exists(test_file): os.remove(test_file)
    
    # Process in chunks to save memory
    first_chunk = True
    chunks_processed = 0
    
    for chunk in pd.read_csv(input_file, chunksize=chunk_size):
        # Random mask for 80/20 split using numpy
        mask = np.random.rand(len(chunk)) > test_size
        train_chunk = chunk[mask]
        test_chunk = chunk[~mask]
        
        mode = 'w' if first_chunk else 'a'
        header = first_chunk
        
        # We MUST ensure the dataset doesn't have broken rows or NaNs in amount/is_fraud
        train_chunk = train_chunk.dropna(subset=['amount', 'is_fraud', 'sender_account', 'receiver_account'])
        test_chunk = test_chunk.dropna(subset=['amount', 'is_fraud', 'sender_account', 'receiver_account'])
        
        train_chunk.to_csv(train_file, mode=mode, header=header, index=False)
        test_chunk.to_csv(test_file, mode=mode, header=header, index=False)
        
        first_chunk = False
        chunks_processed += 1
        print(f"Processed chunk {chunks_processed} ({chunks_processed * chunk_size} rows)...")

    print(f"Done! Saved perfectly to:\n - {train_file}\n - {test_file}")

if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(os.path.dirname(script_dir))
    
    input_csv = os.path.join(project_root, 'dataset 2', 'financial_fraud_detection_dataset.csv')
    train_csv = os.path.join(project_root, 'data', 'train.csv')
    test_csv = os.path.join(project_root, 'data', 'test_stream.csv')
    
    os.makedirs(os.path.dirname(train_csv), exist_ok=True)
    
    split_dataset(input_csv, train_csv, test_csv)
