import json
from pathlib import Path
from urllib.parse import urlparse
import requests
from bs4 import BeautifulSoup

def crawl(url):
    headers = {'User-Agent': 'KnowledgeCrawlerDemo/1.0'}
    resp = requests.get(url, timeout=15, headers=headers)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, 'html.parser')
    for tag in soup(['script', 'style', 'nav', 'footer']):
        tag.decompose()
    title = soup.title.get_text(strip=True) if soup.title else urlparse(url).netloc
    text = soup.get_text(' ')
    lines = [' '.join(line.split()) for line in text.splitlines()]
    lines = [line for line in lines if len(line) > 1]
    seen = set()
    unique = []
    for line in lines:
        if line not in seen:
            seen.add(line)
            unique.append(line)
    return {'url': url, 'title': title, 'content': chr(10).join(unique)}

def save_knowledge(data, output):
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    nl = chr(10)
    if path.suffix.lower() == '.json':
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    else:
        md = '# ' + data['title'] + nl + nl
        md += 'Source: ' + data['url'] + nl + nl
        md += data['content'] + nl
        path.write_text(md, encoding='utf-8')

def main():
    import argparse
    parser = argparse.ArgumentParser(description='Crawl a website into a knowledge file')
    parser.add_argument('url')
    parser.add_argument('-o', '--output', default='knowledge.md')
    args = parser.parse_args()
    data = crawl(args.url)
    save_knowledge(data, args.output)
    print('Saved {} chars to {}'.format(len(data['content']), args.output))

if __name__ == '__main__':
    main()