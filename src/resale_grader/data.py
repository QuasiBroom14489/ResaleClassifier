import pandas as pd


def loadListings(path, n=None):
    #make pandas dataframe object. readcsv returns a frame
    frame = pd.read_csv(path , sep="\t")
    cols = ["train_id", "name", "brand_name", "category_name", "item_condition_id", "price", "shipping"]
    #trim unecessary cols
    frame = frame[cols]
    #trim invalid prices
    frame = frame[frame["price"] > 0]
    frame["brand_name"] = frame["brand_name"].fillna("")
    frame["category_name"] = frame["category_name"].fillna("")

    # if n is None return all valid listings
    # if n = 1000, randomly select 1000 listings
    if n is not None:
        frame = frame.sample(n = n, random_state = 42)

    #ensure frame pos are consecutive int starting from zero
    frame = frame.reset_index(drop = True)
    return frame

if __name__ == "__main__":
    df = loadListings("data/train.tsv", 10)
    print(df.shape)
