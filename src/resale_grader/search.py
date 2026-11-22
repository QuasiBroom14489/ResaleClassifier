from resale_grader.hashmap import HashMap

class AttributeIndex:
    def __init__(self, mapUsed=HashMap):
        self.by_brand = mapUsed()
        self.by_category = mapUsed()
        self.by_condition = mapUsed()

    def build(self, listings):
        #iterrows allows loop through data frame 1 row at a time
        for index, row in listings.iterrows():
            #strip and to lower so that brand names that have trailing spaces or different capitalization are still same
            brand = row["brand_name"].strip().lower()

            if not brand:
                continue

            if brand in self.by_brand:
                self.by_brand.get(brand).append(index)
            else:
                self.by_brand.put(brand, [index])

            category = row["category_name"].strip().lower()
            #the mercari dataset that I am use=ing handles categories with multiple levels Ex: mens/shoes/boots
            #these listing should be stored in: "mens", "mens/shoes", and "mens/shoes/boots"
            parts = category.split("/")
            prefixes = []

            i = 0
            prefix = parts[i]
            while i < len(parts):
                prefixes.append(prefix)
                i+=1

                if i < len(parts):
                    prefix = prefix+ "/" + parts[i]

            #same as by brand check if exists if not add if it does just add the index to the list of vals
            for prefix in prefixes:
                if prefix in self.by_category:
                    self.by_category.get(prefix).append(index)
                else:
                    self.by_category.put(prefix, [index])

            condition = row["item_condition_id"]

            if condition in self.by_condition:
                self.by_condition.get(condition).append(index)
            else:
                self.by_condition.put(condition, [index])

            

            

                    

        

if __name__ == "__main__":
    from resale_grader.data import loadListings

    listings = loadListings("data/subset_10k.tsv")
    index = AttributeIndex()
    index.build(listings)

    print(index.by_condition.get(1)[:10])
    print(index.by_condition.get(3)[:10])


            