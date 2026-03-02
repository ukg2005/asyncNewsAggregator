from datetime import datetime
import json

class DataHandler():
    @staticmethod
    def save(articles, filename='news.json'):
        output = {
            'scraped_at': datetime.now().isoformat(),
            'total_articles': len(articles),
            'articles': articles
        }
        with open(filename, 'w') as fp:
            json.dump(output, fp, indent=4, ensure_ascii=False)
        print(f'Successfully saved {len(articles)} to {filename}')
        