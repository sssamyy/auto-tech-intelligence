from flask import Flask, request, render_template
import pandas as pd
import feedparser  # For RSS feed parsing
from pytrends.request import TrendReq
import datetime
from scrapping_static import *
from scrapping_dynamique import *
from diffusion import *
from analysing import *

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scrape_analyze_crawl', methods=['POST'])
def scrape_analyze_crawl():
    search_query = request.form['search_query']
    urls = ['https://gdpr.eu/']
    all_text = ''
    all_sentences = ''
    all_entities = []
    search_results = []
    report = ''

    if urls:
        for url in urls:
            result = scrape_using_beautifulsoup(url, search_query)  # Synchronous version
            all_text += result[0]
            all_entities.extend(result[1])
            search_results.extend(result[2])
            all_sentences += result[3]
        print(all_sentences)

        # Process entity data into a DataFrame and get a summary
        if all_entities:
            data = {'Entity': [ent for ent in all_entities], 'Label': [ent[1] for ent in all_entities]}
            df = pd.DataFrame(data)
            data_summary = df.describe(include='all').to_dict()
        else:
            data_summary = {"message": "No relevant content found to analyze."}

        # Generate a report based on the scraped text using GPT-2
        if all_text.strip():
            report = generate_report(all_sentences)
        else:
            report = "No relevant content found on the page."

    return render_template('index.html', scraped_text=all_text, analyzed_entities=all_entities, 
                           search_results=search_results, search_query=search_query, 
                           data_summary=data_summary, generated_report=report)

# Function to analyze trends
def analyze_trends(keyword, time_period):
    time_period_map = {
        '7d': 'now 7-d',
        '30d': 'today 1-m',
        '1y': 'today 12-m'
    }
    timeframe = time_period_map.get(time_period, 'now 7-d')
    
    pytrends = TrendReq(hl='en-US', tz=360)
    
    try:
        pytrends.build_payload([keyword], cat=0, timeframe=timeframe, geo='', gprop='')
        trend_data = pytrends.interest_over_time()
        
        if trend_data.empty:
            return "No data available for the selected keyword and time period."
        
        trend_results = [(str(date.date()), value[0]) for date, value in trend_data.iterrows()]
        return trend_results
    except Exception as e:
        print(f"Error: {e}")
        return "An error occurred while fetching trends."

@app.route('/keywords_trends', methods=['GET', 'POST'])
def keyword_trends():
    trend_results = None
    if request.method == 'POST':
        keyword = request.form['keyword']
        time_period = request.form['time_period']
        trend_results = analyze_trends(keyword, time_period)
    return render_template('keyword_trends.html', trend_results=trend_results)

# Route for RSS Feed
@app.route('/rss_feed')
def rss_feed():
    rss_url = request.args.get('rss_url', default='https://rss.nytimes.com/services/xml/rss/nyt/HomePage.xml', type=str)
    articles = get_rss_feed(rss_url)
    return render_template('rss_feed.html', articles=articles)

def get_rss_feed(rss_url):
    """ Fetch and parse the RSS feed from the given URL. Returns a list of RSS entries (news items). """
    feed = feedparser.parse(rss_url)
    articles = []
    for entry in feed.entries:
        articles.append({
            'title': entry.title,
            'link': entry.link,
            'published': entry.get('published', 'No date provided'),
            'summary': entry.get('summary', 'No summary available')
        })
    return articles

if __name__ == '__main__':
    app.run(debug=True)
