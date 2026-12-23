from sklearn.model_selection import train_test_split

from prepare import load_data


def get_splits():
    df = load_data()
    train, rest = train_test_split(
        df, test_size=0.30, stratify=df["label"], random_state=42
    )
    val, test = train_test_split(
        rest, test_size=0.50, stratify=rest["label"], random_state=42
    )
    return train, val, test


if __name__ == "__main__":
    train, val, test = get_splits()
    print(len(train), len(val), len(test))
    print(train["label"].mean(), val["label"].mean(), test["label"].mean())