from resale_grader.data import loadListings
from pathlib import Path

frame = loadListings("data/train.tsv", 10000)
frame.to_csv("data/subset_10k.tsv", sep="\t", index=False)
frame = loadListings("data/train.tsv", 100000)
frame.to_csv("data/subset_100k.tsv", sep="\t", index=False)

