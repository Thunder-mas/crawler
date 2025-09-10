
from flask import Flask, render_template, jsonify
import json
import os
from data_analysis import DoubanAnalysis
import pandas as pd

app = Flask(__name__)

# 确保数据文件存在
DATA_FILE = 'douban_top250.json'
ANALYSIS_IMAGES = [
    'rating_distribution.png',
    'director_works.png',
    'year_distribution.png',
    'country_distribution.png',
    'type_distribution.png',
    'rating_vs_votes.png'
]

def init_data():
    """初始化数据，如果数据文件不存在则运行爬虫"""
    if not os.path.exists(DATA_FILE):
        print("数据文件不存在，正在爬取数据...")
        from douban_top250_spider import DoubanTop250Spider
        spider = DoubanTop250Spider()
        spider.crawl()

    # 运行数据分析
    if not all(os.path.exists(img) for img in ANALYSIS_IMAGES):
        print("分析图表不存在，正在生成分析图表...")
        analyzer = DoubanAnalysis()
        analyzer.generate_report()

@app.route('/')
def index():
    """主页，显示所有分析结果"""
    init_data()

    # 加载数据
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        movies = json.load(f)

    # 获取一些统计信息
    df = pd.DataFrame(movies)
    avg_rating = round(df['rating'].mean(), 2)
    total_movies = len(movies)
    top_directors = df['director'].value_counts().head(5).to_dict()

    return render_template('index.html', 
                          avg_rating=avg_rating, 
                          total_movies=total_movies,
                          top_directors=top_directors,
                          movies=movies)

@app.route('/api/movies')
def get_movies():
    """API端点，返回所有电影数据"""
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        movies = json.load(f)
    return jsonify(movies)

@app.route('/api/statistics')
def get_statistics():
    """API端点，返回统计信息"""
    analyzer = DoubanAnalysis()

    # 生成统计信息
    stats = {
        'avg_rating': round(analyzer.df['rating'].mean(), 2),
        'min_rating': round(analyzer.df['rating'].min(), 2),
        'max_rating': round(analyzer.df['rating'].max(), 2),
        'total_movies': len(analyzer.df),
        'top_directors': dict(analyzer.df['director'].value_counts().head(5)),
        'top_years': dict(analyzer.df['year'].value_counts().head(5)),
        'top_countries': dict(analyzer.df['country'].value_counts().head(5)),
        'top_types': dict(analyzer.df['type'].value_counts().head(5))
    }

    return jsonify(stats)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
