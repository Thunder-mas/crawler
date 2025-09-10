
import requests
from bs4 import BeautifulSoup
import time
import json
import random
import re

class DoubanTop250Spider:
    def __init__(self):
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Edge/91.0.864.59',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Firefox/89.0',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/14.1.1 Safari/605.1.15'
        ]
        self.headers = {
            'User-Agent': random.choice(self.user_agents),
            'Cookie': 'SINAGLOBAL=9152678669089.314.1669943528256; ALF=1701479549; SUB=_2AkMTQG7bf8NxqwJRmPoRzmrrbYVzzQnEieKlHJ8AJRMxHRl-yT9kqmxStRB6OMBANJQYkzhpsz5-G63qzhZKPtQHE0qL; SUBP=0033WrSXqPxfM72-Ws9jqgMF55529P9D9WW-AkDeL3pMP0kErnIGlAJb; _s_tentry=passport.weibo.com; UOR=,,www.baidu.com; Apache=6236675513295.868.1679614446131; ULV=1679614446132:2:1:1:6236675513295.868.1679614446131:1669943528258',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.9',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8,en-US;q=0.7',
            'Referer': 'https://movie.douban.com/top250'
        }
        self.base_url = 'https://movie.douban.com/top250'
        self.movies = []
        self.session = requests.Session()
        self.session.headers.update(self.headers)

    def get_page(self, url):
        try:
            # 随机延迟，避免请求过快，增加延迟范围
            time.sleep(random.uniform(3, 7))
            # 每次请求更新User-Agent
            self.session.headers.update({'User-Agent': random.choice(self.user_agents)})
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return response.text
        except requests.RequestException as e:
            print(f"请求失败: {e}")
            return None

    def parse_page(self, html):
        soup = BeautifulSoup(html, 'html.parser')
        movie_list = soup.find_all('div', class_='item')

        for movie in movie_list:
            # 电影排名
            # 电影排名
            rank = movie.find('div', class_='pic').find('em').text

            # 电影链接
            movie_url = movie.find('div', class_='hd').find('a')['href']

            # 电影标题（可能有中文和外文两个标题）
            title = movie.find('span', class_='title').text
            other_title = ''
            other_title_tag = movie.find('span', class_='other')
            if other_title_tag:
                other_title = other_title_tag.text.strip()

            # 评分
            rating_tag = movie.find('span', class_='rating_num')
            rating = rating_tag.text if rating_tag else 'N/A'

            # 评价人数
            star_div = movie.find('div', class_='star')
            votes = '0'
            if star_div:
                spans = star_div.find_all('span')
                if spans and len(spans) >= 4:
                    votes = spans[-1].text.replace('人评价', '')

            # 一句话评价
            quote = ''
            quote_tag = movie.find('span', class_='inq')
            if quote_tag:
                quote = quote_tag.text

            # 获取详细信息（导演、主演、年份、国家、类型）
            detail_html = self.get_page(movie_url)
            if detail_html:
                detail_soup = BeautifulSoup(detail_html, 'html.parser')
                info = detail_soup.find('div', id='info').text.strip()

                # 使用正则表达式提取信息
                director = self.extract_info(info, r'导演: (.+)')
                writer = self.extract_info(info, r'编剧: (.+)')
                actors = self.extract_info(info, r'主演: (.+)')
                year = self.extract_info(info, r'年份: (.+)')
                country = self.extract_info(info, r'制片国家/地区: (.+)')
                movie_type = self.extract_info(info, r'类型: (.+)')

                movie_data = {
                    'rank': rank,
                    'title': title,
                    'other_title': other_title,
                    'rating': float(rating),
                    'votes': int(votes),
                    'quote': quote,
                    'director': director,
                    'writer': writer,
                    'actors': actors,
                    'year': year,
                    'country': country,
                    'type': movie_type,
                    'url': movie_url
                }
                self.movies.append(movie_data)

    def extract_info(self, text, pattern):
        match = re.search(pattern, text)
        if match:
            return match.group(1).strip()
        return ''

    def save_to_file(self, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.movies, f, ensure_ascii=False, indent=4)

    def crawl(self):
        start_url = self.base_url
        html = self.get_page(start_url)
        if html:
            self.parse_page(html)

            # 处理后续页面
            for i in range(1, 10):  # 共10页
                next_url = f"{self.base_url}?start={i*25}"
                print(f"正在爬取第 {i+1} 页: {next_url}")
                html = self.get_page(next_url)
                if html:
                    self.parse_page(html)
                else:
                    print(f"第 {i+1} 页爬取失败")

        # 保存结果
        self.save_to_file('douban_top250.json')
        print(f"爬取完成，共获取 {len(self.movies)} 部电影")
        return self.movies


if __name__ == '__main__':
    spider = DoubanTop250Spider()
    spider.crawl()
