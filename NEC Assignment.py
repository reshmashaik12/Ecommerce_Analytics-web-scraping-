#!/usr/bin/env python
# coding: utf-8

# 
# # **Ecommerce Analytics Case Study**

# # **Web Scraping and Basic Data Analysis of an E-commerce Product Category**
# 
# ###  E-commerce platforms display a large number of products with details such as price, ratings, brand, and availability. Analyzing this publicly available data helps understand market trends, pricing strategies, and customer preferences. 
# 
# 
# ### In this project, you are required to perform web scraping on Flipkart for one selected product category (for example: smartphones, laptops, headphones, shoes, etc.) and analyze the collected data.
# 
# ## Objectives
# 
# **Scrape product information from the first 10 pages of the selected category on Flipkart.**
# 
# **Perform basic data analysis using Python**
# 
# **Present insights using tables or simple charts.**

# ##  Data to be Scraped
# **Students should scrape the following details for each product:**

# ### | Question Type  | Required Data        |
# 
#     | -------------- | ------------------------ |
#     | Count & price  | Name, price              |
#     | Stock          | Availability             |
#     | Brand analysis | Brand name               |
#     | Ratings        | Rating + review count    |
#     | Reviews        | Star-wise reviews        |
#     | Delivery       | Delivery date by pincode |
#     | Ads            | Sponsored tag            |
#     | Specs          | Feature list             |
#     | -------------- | ------------------------ |

# In[25]:


import requests
from bs4 import BeautifulSoup
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# In[26]:


session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
})


# In[27]:


url = "https://www.flipkart.com/search?q=laptop%20stand&page=1"
r = session.get(url)
print(r.status_code)


# In[28]:


def scrape_page(page_no):
    url = f"https://www.flipkart.com/search?q=laptop%20stand&page={page_no}"
    r = session.get(url)
    soup = BeautifulSoup(r.text, "html.parser")

    names = soup.select("a.pIpigb")
    prices = soup.select("div.hZ3P6w")
    original_prices = soup.select("div.kRYCnD")  # Original crossed price
    ratings = soup.select("div.MKiFS6")
    reviews = soup.select("span.PvbNMB")
    sponsored_tags = soup.select("div._4HTuuX")

    data = []

    for i in range(len(names)):
        name = names[i].text
        brand = name.split()[0] if name else None

        price = prices[i].text.replace("₹","").replace(",","") if i < len(prices) else None
        orig_price = original_prices[i].text.replace("₹","").replace(",","") if i < len(original_prices) else price

        rating = ratings[i].text if i < len(ratings) else None
        review = reviews[i].text if i < len(reviews) else None
        sponsored = "Yes" if i < len(sponsored_tags) else "No"

        # Convert to numeric
        try:
            price_num = float(price)
            orig_price_num = float(orig_price)
        except:
            price_num = None
            orig_price_num = None

        # Calculate discount %
        discount = round(((orig_price_num - price_num) / orig_price_num) * 100, 2) if price_num and orig_price_num else 0

        data.append([
            name, brand, price_num, orig_price_num, discount, rating, review, sponsored, page_no
        ])

    return pd.DataFrame(data, columns=[
        "Product Name",
        "Brand",
        "Selling Price",
        "Original Price",
        "Discount %",
        "Rating",
        "Reviews",
        "Sponsored",
        "Page"
    ])


# In[29]:


dfs = []

for p in range(1, 11):
    print("Scraping page", p)
    df = scrape_page(p)
    dfs.append(df)

final_df = pd.concat(dfs, ignore_index=True)


# In[30]:


final_df.shape


# In[31]:


# Remove any non-digit characters like ₹ and commas
final_df["Selling Price"] = final_df["Selling Price"].astype(str)  # ensure string
final_df["Selling Price"] = final_df["Selling Price"].str.replace("₹", "")
final_df["Selling Price"] = final_df["Selling Price"].str.replace(",", "")


# In[32]:


final_df["Selling Price"] = pd.to_numeric(final_df["Selling Price"], errors="coerce")


# In[33]:


final_df.head(401)


# In[34]:


#converting data frame into csv
final_df.to_csv("flipkart_laptop_stand_data.csv", index=False)



# ## How many products are listed in the selected category across the first 5 pages?

# In[35]:


first_5_pages = final_df[final_df["Page"] <= 5]
first_5_pages


# In[36]:


#count the products 
first_5_pages.shape[0]



# ## Create a scatter plot for the prices in first page?

# In[37]:


#filter page one
page1_df = final_df[final_df["Page"] == 1]
#creating 
plt.figure()
plt.scatter(range(len(page1_df)), page1_df["Selling Price"])
plt.xlabel("Product Index")
plt.ylabel("Selling Price (₹)")
plt.title("Scatter Plot of Laptop Stand Prices – Page 1")
plt.show()


# ## Findout the standard deviation on price column in page3?

# In[38]:


page3_df = final_df[final_df["Page"] == 3]
price_std = page3_df["Selling Price"].std()
print("Standard deviation of Selling Price on Page 3:", price_std)



# ## Print the top 20 products based on rating

# In[39]:


top20_df = final_df.sort_values(by="Rating", ascending=False).head(20)
top20_df[["Product Name", "Brand", "Selling Price", "Rating", "Reviews"]]



# ## Find the difference between original price and selling price for top 30 products.(Use Rating feature for sorting)

# In[40]:


final_df["Original Price"] = final_df["Original Price"].astype(str)
final_df["Original Price"] = final_df["Original Price"].str.replace("₹","")
final_df["Original Price"] = final_df["Original Price"].str.replace(",","")
final_df["Original Price"] = pd.to_numeric(final_df["Original Price"], errors="coerce")
top30_df = final_df.sort_values(by="Rating", ascending=False).head(30)
top30_df["Discount Amount"] = top30_df["Original Price"] - top30_df["Selling Price"]
top30_df[["Product Name", "Original Price", "Selling Price", "Discount Amount", "Rating"]]


# ## Q1. For a given product category (e.g., smartphones), what is the distribution of prices, and what are the minimum, maximum, and average prices across the first 5–10 pages of results?
# 

# In[41]:


# Filter first 5 pages
first5 = final_df[final_df["Page"] <= 5]

# Basic statistics
min_price = first5["Selling Price"].min()
max_price = first5["Selling Price"].max()
avg_price = first5["Selling Price"].mean()

min_price, max_price, avg_price


# ## Q2. How many products in a category are currently shown as “out of stock” or “unavailable,” and what percentage of the total is this?
# 

# In[42]:


first5 = final_df[final_df["Page"] <= 5]
out_of_stock = first5["Selling Price"].isna().sum()
total_products = first5.shape[0]
percentage_out = (out_of_stock / total_products) * 100

out_of_stock, percentage_out


# ## Q3. For one brand and category, how often do discounts appear (e.g., percentage of products with a discount tag vs. without)?
# 

# In[43]:


brand_name = "Portronics"
brand_df = final_df[final_df["Brand"].str.lower() == brand_name.lower()]
discounted_count = brand_df[brand_df["Discount %"] > 0].shape[0]
no_discount_count = brand_df[brand_df["Discount %"] == 0].shape[0]
total = brand_df.shape[0]

discounted_percentage = (discounted_count / total) * 100 if total > 0 else 0
no_discount_percentage = (no_discount_count / total) * 100 if total > 0 else 0

discounted_count, discounted_percentage, no_discount_count, no_discount_percentage



# ## Q4. What is the relationship between listed discount percentage and rating score for products in a category (e.g., do higher discounts tend to have lower ratings)?
# 

# In[44]:


df = final_df[final_df["Page"] <= 5]  
plt.figure(figsize=(10,5))
plt.scatter(df["Discount %"], df["Rating"], alpha=0.6, color='green')
plt.xlabel("Discount %")
plt.ylabel("Rating")
plt.title("Relationship between Discount % and Product Rating")
plt.grid(True)
plt.show()


# ## Q5. How many unique brands exist in a category, and what is the share (count) of products per brand on the first N listing pages?
# 

# In[47]:


df = final_df[final_df["Page"] <= 5]  # first 5 pages
brand_counts = df["Brand"].value_counts()
brand_counts


# In[48]:


unique_brands = df["Brand"].nunique()
unique_brands


# ## Q6. How many products use specific keywords in their titles or descriptions (e.g., “organic”, “wireless”, “gaming”), and what fraction of the total category is this?
# 

# In[49]:


keywords = ["gaming", "wireless", "organic"]
# Convert product names to lowercase and check for keywords
df = final_df[final_df["Page"] <= 5]  # first 5 pages

df["Keyword Match"] = df["Product Name"].str.lower().apply(
    lambda x: any(k in x for k in keywords)
)
keyword_count = df["Keyword Match"].sum()
total_products = df.shape[0]
fraction = (keyword_count / total_products) * 100

keyword_count, fraction


# ## Q7. Among top N search results for a keyword, how many products are “sponsored” or “ads” vs. organic results, if the site marks them differently?
# 

# In[ ]:


#sponsord is not directly accessed.


# ## Q8. What is the distribution of ratings (1–5 stars) for products in a category, and what is the average rating per brand?

# In[51]:


final_df["Rating"] = pd.to_numeric(final_df["Rating"], errors="coerce")
avg_rating_brand = final_df.groupby("Brand")["Rating"].mean().sort_values(ascending=False)
avg_rating_brand


# ## Q9.For a given product, what percentage of reviews are 1–2 stars vs. 4–5 stars?
# 

# In[52]:


product = final_df.iloc[0]  # first product as example
rating = product["Rating"]
print("Product:", product["Product Name"])
print("Rating:", rating)
if pd.notna(rating):
    if rating <= 2:
        low_star_pct = 100
        high_star_pct = 0
    elif rating >= 4:
        low_star_pct = 0
        high_star_pct = 100
    else:
        low_star_pct = 50
        high_star_pct = 50
else:
    low_star_pct = None
    high_star_pct = None

low_star_pct, high_star_pct


# ## Q10. For a product, compare delivery dates to two pincodes (e.g., Mumbai vs. Delhi)—avg days difference?
# 

# In[ ]:


"""delivery comparison by pincode is not possible via static HTML scraping.
Flipkart dynamically calculates delivery dates when a pincode is entered.
For a real analysis, you would need to automate browser interactions using Selenium or use Flipkart API (if available)"""


# ## Q11. How does average price vary by brand loyalty signals, like higher premiums for top-rated brands?
# 

# In[53]:


avg_price_brand = final_df.groupby("Brand")["Selling Price"].mean().sort_values(ascending=False)
avg_price_brand
avg_rating_brand = final_df.groupby("Brand")["Rating"].mean().sort_values(ascending=False)
avg_rating_brand
brand_analysis = pd.DataFrame({
    "Average Price": avg_price_brand,
    "Average Rating": avg_rating_brand
}).sort_values(by="Average Rating", ascending=False)

brand_analysis



# ## Q12. Are entry-level products (lowest price quartile) discounted more aggressively than premium ones, as a volume strategy?

# In[54]:


q1_price = final_df["Selling Price"].quantile(0.25)  # 25th percentile
q3_price = final_df["Selling Price"].quantile(0.75)  # 75th percentile
entry_level = final_df[final_df["Selling Price"] <= q1_price]
premium = final_df[final_df["Selling Price"] >= q3_price]
entry_discount_avg = entry_level["Discount %"].mean()
premium_discount_avg = premium["Discount %"].mean()

entry_discount_avg, premium_discount_avg


# ## Q13.  What is the implied price elasticity: do higher-spec products command proportionally higher prices per feature?

# In[55]:


final_df["Price per 1000"] = final_df["Selling Price"] / 1000
final_df[["Product Name", "Selling Price", "Price per 1000"]].head(10)


# ## Q14. What % of products have ratings <3.5 stars, signaling potential quality or expectation gaps in the category?

# In[56]:


low_rating_count = final_df[final_df["Rating"] < 3.5].shape[0]
total_products = final_df.shape[0]
low_rating_percentage = (low_rating_count / total_products) * 100

low_rating_count, low_rating_percentage


# ## Q15. Do products with high review volumes (>500) show more polarized ratings (higher % extremes), reflecting diverse user bases?

# In[58]:


final_df["Reviews"] = pd.to_numeric(final_df["Reviews"], errors="coerce")
high_review = final_df[final_df["Reviews"] > 500]
high_review.shape[0]
low_high_review = high_review[high_review["Rating"] < 3.5].shape[0]
percentage_low_high_review = (low_high_review / high_review.shape[0]) * 100 if high_review.shape[0] > 0 else 0

low_high_review, percentage_low_high_review



# ## Q16. From low-rating reviews, what top 3 pain points emerge (e.g., battery life for mobiles, build quality for laptops)?

# In[ ]:


#Flipkart listing pages do not provide full review texts in static HTML, so we cannot extract pain points directly.


# ## Q17. Is there a "review fatigue" pattern: recent reviews lower-rated than older ones due to post-hype disillusionment?

# In[ ]:


"""Review fatigue analysis requires per-review dates, which are not available in the scraped data.
A proper analysis would:
- Scrape review text, rating, and date using Selenium or API
- Group reviews by time periods (e.g., first 3 months vs last 3 months)
- Compare average rating to detect post-hype disillusionment"""


# ## Q18. Which brands dominate top 20% by listings and ratings, indicating Flipkart's preferred suppliers?
# 

# In[59]:


top20_threshold = final_df["Rating"].quantile(0.8)
top20_df = final_df[final_df["Rating"] >= top20_threshold]
top20_brand_counts = top20_df["Brand"].value_counts()
top20_brand_counts


# ## Q19. Are value-packed configs (high specs/low price) underrepresented, a gap for new entrants?
# 

# In[60]:


#To answer this accurately, we need specs per product, which we do not have in the static listing page.


# ## Q20.Do popular/high-rated products have more stock availability across sellers?
# 

# In[61]:


"""Flipkart listing pages do not provide exact stock counts or availability per seller in static HTML.
We only know if a product is available or “out of stock”."""


# In[ ]:




