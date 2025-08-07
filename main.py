import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
import nltk
from gensim import corpora, models
import matplotlib.pyplot as plt

# Download necessary NLTK data (only needs to be done once)
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet')
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

# 1. Data Preparation (Synthetic News Data)
data = {
    'date': pd.to_datetime(['2023-01-01', '2023-01-15', '2023-02-01', '2023-02-15', '2023-03-01', '2023-03-15']),
    'article': [
        "The government announced new economic policies to boost growth.",
        "Inflation continues to rise, impacting consumer spending.",
        "The central bank is expected to raise interest rates.",
        "New technology is revolutionizing the healthcare industry.",
        "Scientists discover a new planet in a distant galaxy.",
        "Climate change activists protest against fossil fuels."
    ]
}
df = pd.DataFrame(data)

# 2. Text Preprocessing
stop_words = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

def preprocess(text):
    text = text.lower()
    tokens = nltk.word_tokenize(text)
    tokens = [token for token in tokens if token.isalpha()]
    tokens = [token for token in tokens if token not in stop_words]
    tokens = [lemmatizer.lemmatize(token) for token in tokens]
    return tokens

df['processed_article'] = df['article'].apply(preprocess)

# 3. Topic Modeling (LDA)
def create_lda_model(processed_articles, num_topics=2):
    dictionary = corpora.Dictionary(processed_articles)
    corpus = [dictionary.doc2bow(text) for text in processed_articles]
    lda_model = models.LdaModel(corpus, num_topics=num_topics, id2word=dictionary, passes=15)
    return dictionary, corpus, lda_model

dictionary, corpus, lda_model = create_lda_model(df['processed_article'])

# Function to get topic distribution for each document
def get_document_topics(lda_model, corpus):
    document_topics = []
    for i, row in enumerate(corpus):
        topics = lda_model.get_document_topics(row)
        document_topics.append(topics)
    return document_topics

document_topics = get_document_topics(lda_model, corpus)
df['document_topics'] = document_topics

# Extract dominant topic for each document
def get_dominant_topic(document_topics):
    dominant_topics = []
    for topics in document_topics:
        if topics: # Check if the list is not empty
            dominant_topic = max(topics, key=lambda item: item[1])[0]
            dominant_topics.append(dominant_topic)
        else:
            dominant_topics.append(None) # Handle empty topic lists
    return dominant_topics

df['dominant_topic'] = get_dominant_topic(document_topics)

# 4. Time-Based Analysis (Topic Prevalence)
topic_prevalence = df.groupby('date')['dominant_topic'].value_counts().unstack(fill_value=0)

# 5. Visualization (Topic Prevalence over Time)
topic_prevalence.plot(kind='line', marker='o')
plt.title('Topic Prevalence Over Time')
plt.xlabel('Date')
plt.ylabel('Number of Articles')
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('topic_prevalence.png') # Save the plot to a file
plt.show()

# Print the topics
for idx, topic in lda_model.print_topics(-1):
    print('Topic: {} \nWords: {}'.format(idx, topic))