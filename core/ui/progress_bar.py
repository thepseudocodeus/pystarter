from tqdm import tqdm

def progress_iter(iterable, desc="Progress"):
    return tqdm(iterable, desc=desc)
