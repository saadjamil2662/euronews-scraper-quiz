import time
from flask import Flask, request, jsonify
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer

app = Flask(__name__)

def setup_driver():
    options = Options()
    options.binary_location = '/usr/bin/chromium'
    
    options.add_argument('--headless=new')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1920,1080')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--disable-extensions')
    options.page_load_strategy = 'none' 
    
    service = Service('/usr/bin/chromedriver')
    driver = webdriver.Chrome(service=service, options=options)
    driver.set_page_load_timeout(30) 
    return driver

def summarize_text(text, sentences_count=4):
    if not text.strip():
        return "No content to summarize."
    try:
        parser = PlaintextParser.from_string(text, Tokenizer("english"))
        summarizer = LsaSummarizer()
        summary_sentences = summarizer(parser.document, sentences_count)
        return " ".join([str(sentence) for sentence in summary_sentences])
    except Exception as e:
        return f"Summarization failed: {str(e)}"

@app.route('/get', methods=['GET'])
def get_news():
    keyword = request.args.get('keyword')
    
    result_data = {
        'registration': 'FA23-BAI-046',
        'newssource': 'Euronews',
        'keyword': keyword if keyword else "None provided",
        'url': '',
        'summary': ''
    }

    if not keyword:
        result_data['summary'] = "Error: Please provide a keyword parameter."
        return jsonify(result_data), 400

    driver = setup_driver()
    
    try:
        # 1. Search Euronews for the keyword
        search_url = f"https://www.euronews.com/search?query={keyword}"
        driver.get(search_url)

        # 2. Find the first article from the search results
        wait = WebDriverWait(driver, 30)
        first_article_link = wait.until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "article a"))
        )
        article_url = first_article_link.get_attribute('href')
        result_data['url'] = article_url

        # 3. Visit the article page and extract text
        driver.get(article_url)
        
        # INCREASED WAIT TIME: Give the article 8 seconds to fully load
        time.sleep(8)
        
        # INDESTRUCTIBLE TEXT EXTRACTOR
        paragraphs = driver.find_elements(By.TAG_NAME, "p")
        valid_texts = [p.text.strip() for p in paragraphs if len(p.text.strip().split()) > 10]
        
        # Fallback: If paragraphs are hidden or empty, read the whole page body
        if not valid_texts:
            body_element = driver.find_element(By.TAG_NAME, "body")
            lines = body_element.text.split('\n')
            valid_texts = [line.strip() for line in lines if len(line.strip().split()) > 10]
                
        article_text = " ".join(valid_texts)

        # 4. Summarize the content
        result_data['summary'] = summarize_text(article_text)

    except Exception as e:
        result_data['summary'] = f"Scraping failed. Error: {str(e)}"
    finally:
        driver.quit()

    return jsonify(result_data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=7000)
