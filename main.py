import pandas as pd
import os
import chardet
import requests
from bs4 import BeautifulSoup
import os
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
import nltk
import string
import re

# Load input data
df = pd.read_excel("Inputs/Input.xlsx", engine="openpyxl")

# Load output structure
output_df = pd.read_excel("Inputs/Output Data Structure.xlsx", engine="openpyxl")

# Display first few rows
df.head()

urls = df['URL'].tolist()  # Converts Series to a list


#Load Stopwords and master dictionary

# Path to the folder containing stopword files
stopwords_folder = "Inputs\StopWords"

# Set to store all stopwords
stopwords = set()

# Function to detect file encoding
def detect_encoding(file_path):
    with open(file_path, "rb") as raw_file:
        result = chardet.detect(raw_file.read(10000))  # Read a chunk
        return result["encoding"]

# Loop through all stopword files in the folder
for filename in os.listdir(stopwords_folder):
    file_path = os.path.join(stopwords_folder, filename)
    
    if os.path.isfile(file_path):  # Ensure it's a file
        try:
            # Detect encoding
            encoding = detect_encoding(file_path)

            # Open file with detected encoding
            with open(file_path, "r", encoding=encoding, errors="ignore") as file:
                for line in file:
                    # Extract stopword before '|' (if present), strip spaces, and convert to uppercase
                    word = line.split("|")[0].strip().lower()
                    if word:  # Ensure it's not empty
                        stopwords.add(word)

        except Exception as e:
            print(f"Error reading {filename}: {e}")

# Print total stopwords loaded
print(f"Total stopwords loaded: {len(stopwords)}")


# Load Master Dictionary
positive_words = set()
negative_words = set()
dictionary_dir = "Inputs/MasterDictionary"

for filename in os.listdir(dictionary_dir):
    path = os.path.join(dictionary_dir, filename)

    # Detect encoding
    encoding = detect_encoding(path)

    with open(path, "r", encoding=encoding, errors="ignore") as f:
        words = set(f.read().splitlines())
        
        if "positive" in filename.lower():
            positive_words = words
        elif "negative" in filename.lower():
            negative_words = words

print(f"Loaded {len(positive_words)} positive words and {len(negative_words)} negative words.")


# Function to extract title and article text from a URL
def extract_article(url):
    try:
        response = requests.get(url, timeout=40)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")

        # Extract the main heading (title)
        main_heading = soup.find("h1", class_="entry-title")
        title = main_heading.get_text(strip=True) if main_heading else "No Title Found"

        # Extract the content div
        content_div = soup.find("div", class_="td-post-content")
        if not content_div:
            print(f"⚠️ No content found for {url}")
            return title  # Return at least the title

        # Extract key elements while preserving order
        elements = content_div.find_all(["h1", "h2", "h3", "h4", "h5", "h6", "p", "ul", "ol", "blockquote"])

        extracted_text = []
        for element in elements:
            if element.name in ["ul", "ol"]:
                extracted_text.append("\n".join(f"- {li.get_text(strip=True)}" for li in element.find_all("li")))
            else:
                extracted_text.append(element.get_text(strip=True))

        # Combine title with extracted content
        full_text = f"{title}\n\n" + "\n\n".join(filter(None, extracted_text))  # Remove empty strings

        return full_text

    except requests.RequestException as e:  # Handle request-related errors
        print(f"❌ Error fetching {url}: {e}")
        return "Error"
        
        
# Create directory to store extracted articles
output_dir = "Extracted_Articles"
os.makedirs(output_dir, exist_ok=True)


# Function to process a single URL
def process_url(row):
    url_id = row["URL_ID"]
    url = row["URL"]

    # Extract text
    article_text = extract_article(url)

    # Save to text file
    if article_text not in ["Error", "No Content Found"]:
        file_path = os.path.join(output_dir, f"{url_id}.txt")
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(article_text)
    
    return url_id

# Number of threads for parallel execution
num_threads = 20  # Adjust based on your internet speed and system capabilities

# Start parallel processing
total_articles = len(df)
start_time = time.time()

with ThreadPoolExecutor(max_workers=num_threads) as executor:
    futures = {executor.submit(process_url, row): row["URL_ID"] for _, row in df.iterrows()}
    
    for i, future in enumerate(as_completed(futures), start=1):
        url_id = futures[future]
        try:
            future.result()  # Get the result (if any exception occurs, it will be raised here)
            progress = (i / total_articles) * 100
            print(f"✅ Progress: {progress:.2f}% ({i}/{total_articles} articles done)")
        except Exception as e:
            print(f"⚠️ Error processing {url_id}: {e}")

end_time = time.time()
print("✅ Extraction complete! All articles saved in 'Extracted_Articles' folder.")
print(f"⏳ Total execution time: {end_time - start_time:.2f} seconds")



# Define folder where extracted articles are stored
folder = "Extracted_Articles"

# List to store data
articles_data = []

# Read each text file and store data
for file_name in os.listdir(folder):
    file_path = os.path.join(folder, file_name)
    
    # Read content of the file
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read().lower()
        
        # Extract URL_ID from filename (assuming it's the filename without .txt)
        url_id = file_name.replace(".txt", "")
        
        # Store in list
        articles_data.append({"URL_ID": url_id, "Article_Text": text})

# Convert list to DataFrame
df_articles = pd.DataFrame(articles_data)



# Function to remove stopwords from text
def remove_stopwords(text, stopwords_set):
    words = text.split()  # Tokenize text into words
    filtered_words = [word for word in words if word not in stopwords_set]  # Remove stopwords
    return " ".join(filtered_words)  # Join words back into a sentence

# Apply stopword removal to the 'Article_Text' column
df_articles["Article_Text"] = df_articles["Article_Text"].apply(lambda text: remove_stopwords(text, stopwords))

# Display the updated DataFrame
df_articles.head()





# Download required NLTK resources
nltk.download('punkt', force=True)
nltk.download('punkt_tab', force=True)

# Convert URL_ID-URL mapping to dictionary
url_dict = dict(zip(df["URL_ID"].astype(str), df["URL"]))

# Function to count syllables in a word
def count_syllables(word):
    vowels = "aeiou"
    word = word.lower()
    count = sum(1 for char in word if char in vowels)

    # Handle exceptions
    if word.endswith(("es", "ed")) and len(word) > 2:
        count -= 1

    return max(1, count)

# Function to count personal pronouns
def count_personal_pronouns(text):
    pronouns = re.findall(r'\b(I|we|my|ours|us)\b', text, re.IGNORECASE)
    return len(pronouns)

# Define folder containing articles
folder = "Extracted_Articles"
articles_data = []

# Read each text file and process
for file_name in os.listdir(folder):
    file_path = os.path.join(folder, file_name)

    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read().lower()

    # Tokenize sentences and words
    sentences = nltk.sent_tokenize(text)
    words = nltk.word_tokenize(text)

    # Remove punctuation and stopwords
    words = [word for word in words if word.isalpha() and word not in stopwords]

    # Compute sentiment scores
    positive_score = sum(1 for word in words if word in positive_words)
    negative_score = sum(1 for word in words if word in negative_words)
    polarity_score = (positive_score - negative_score) / ((positive_score + negative_score) + 0.000001)
    subjectivity_score = (positive_score + negative_score) / (len(words) + 0.000001)

    # Compute readability metrics
    avg_sentence_length = len(words) / len(sentences)
    complex_words = [word for word in words if count_syllables(word) > 2]
    percentage_complex_words = len(complex_words) / len(words)
    fog_index = 0.4 * (avg_sentence_length + percentage_complex_words)

    # Compute other word statistics
    word_count = len(words)
    syllable_count_per_word = sum(count_syllables(word) for word in words) / len(words)
    personal_pronouns = count_personal_pronouns(text)
    avg_word_length = sum(len(word) for word in words) / len(words)

    # Extract URL_ID from file name
    url_id = file_name.replace(".txt", "")

    # Store results
    articles_data.append({
        "URL_ID": url_id,
        "URL": url_dict.get(url_id, "Not Found"),  # Fetch URL from dictionary
        "POSITIVE SCORE": positive_score,
        "NEGATIVE SCORE": negative_score,
        "POLARITY SCORE": polarity_score,
        "SUBJECTIVITY SCORE": subjectivity_score,
        "AVG SENTENCE LENGTH": avg_sentence_length,
        "PERCENTAGE OF COMPLEX WORDS": percentage_complex_words,
        "FOG INDEX": fog_index,
        "AVG NUMBER OF WORDS PER SENTENCE": avg_sentence_length,
        "COMPLEX WORD COUNT": len(complex_words),
        "WORD COUNT": word_count,
        "SYLLABLE PER WORD": syllable_count_per_word,
        "PERSONAL PRONOUNS": personal_pronouns,
        "AVG WORD LENGTH": avg_word_length
    })

# Convert results to DataFrame
df_results = pd.DataFrame(articles_data)

df_results.to_csv("text_analysis_results.csv", index=False)

print("Process complete! Check the output file 'text_analysis_results.csv'")