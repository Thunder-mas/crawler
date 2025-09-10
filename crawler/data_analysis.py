
import json
import matplotlib.pyplot as plt
import pandas as pd
from collections import Counter
import seaborn as sns
import numpy as np

# 设置中文显示
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

class DoubanAnalysis:
    def __init__(self, data_file='douban_top250.json'):
        # 加载数据
        with open(data_file, 'r', encoding='utf-8') as f:
            self.movies = json.load(f)

        # 转换为DataFrame
        self.df = pd.DataFrame(self.movies)

        # 数据预处理
        self.df['rating'] = self.df['rating'].astype(float)
        self.df['votes'] = self.df['votes'].astype(int)
        # 将空字符串替换为 NaN，然后转换为 float 类型，因为 int 类型不支持 NaN
        self.df['year'] = pd.to_numeric(self.df['year'], errors='coerce').fillna(0).astype(int)

    def analyze_rating_distribution(self):
        """分析评分分布"""
        plt.figure(figsize=(10, 6))
        sns.histplot(self.df['rating'], bins=20, kde=True)
        plt.title('豆瓣Top250电影评分分布')
        plt.xlabel('评分')
        plt.ylabel('电影数量')
        plt.savefig('rating_distribution.png')
        plt.close()

        # 打印评分统计信息
        print("评分统计信息:")
        print(self.df['rating'].describe())
        print(f"最高评分电影: {self.df.loc[self.df['rating'].idxmax()]['title']} ({self.df.loc[self.df['rating'].idxmax()]['rating']}分)")
        print(f"最低评分电影: {self.df.loc[self.df['rating'].idxmin()]['title']} ({self.df.loc[self.df['rating'].idxmin()]['rating']}分)")

    def analyze_director_works(self):
        """分析导演作品数量"""
        # 提取导演信息
        directors = []
        for director in self.df['director']:
            if director:  # 确保不是空值
                # 处理多个导演的情况
                for d in director.split(' / '):
                    directors.append(d.strip())

        # 统计每个导演的作品数量
        director_counts = Counter(directors)

        # 获取作品数量最多的前15位导演
        top_directors = director_counts.most_common(15)

        # 创建DataFrame
        df_directors = pd.DataFrame(top_directors, columns=['导演', '作品数量'])

        # 绘制柱状图
        plt.figure(figsize=(12, 8))
        sns.barplot(x='作品数量', y='导演', data=df_directors, palette='viridis')
        plt.title('豆瓣Top250导演作品数量排名 (前15名)')
        plt.tight_layout()
        plt.savefig('director_works.png')
        plt.close()

        # 打印导演信息
        print("作品数量最多的导演 (前10名):")
        for director, count in top_directors[:10]:
            print(f"{director}: {count}部作品")

    def analyze_year_distribution(self):
        """分析年份分布"""
        plt.figure(figsize=(12, 6))
        sns.countplot(y='year', data=self.df, order=self.df['year'].value_counts().index[:20])
        plt.title('豆瓣Top250电影年份分布 (前20名)')
        plt.xlabel('电影数量')
        plt.ylabel('年份')
        plt.tight_layout()
        plt.savefig('year_distribution.png')
        plt.close()

        # 打印年份信息
        print("电影数量最多的年份 (前10名):")
        year_counts = self.df['year'].value_counts().head(10)
        for year, count in year_counts.items():
            print(f"{year}年: {count}部电影")

    def analyze_country_distribution(self):
        """分析国家/地区分布"""
        # 提取国家/地区信息
        countries = []
        for country in self.df['country']:
            if country:  # 确保不是空值
                # 处理多个国家的情况
                for c in country.split(' / '):
                    countries.append(c.strip())

        # 统计每个国家/地区的电影数量
        country_counts = Counter(countries)

        # 获取电影数量最多的前10个国家/地区
        top_countries = country_counts.most_common(10)

        # 创建DataFrame
        df_countries = pd.DataFrame(top_countries, columns=['国家/地区', '电影数量'])

        # 绘制饼图
        plt.figure(figsize=(10, 8))
        plt.pie(df_countries['电影数量'], labels=df_countries['国家/地区'], autopct='%1.1f%%', startangle=140)
        plt.title('豆瓣Top250电影国家/地区分布')
        plt.axis('equal')  # 保证饼图是圆形的
        plt.tight_layout()
        plt.savefig('country_distribution.png')
        plt.close()

        # 打印国家/地区信息
        print("电影数量最多的国家/地区 (前10名):")
        for country, count in top_countries:
            print(f"{country}: {count}部电影")

    def analyze_movie_types(self):
        """分析电影类型分布"""
        # 提取电影类型
        types = []
        for movie_type in self.df['type']:
            if movie_type:  # 确保不是空值
                # 处理多个类型的情况
                for t in movie_type.split(' / '):
                    types.append(t.strip())

        # 统计每个类型的电影数量
        type_counts = Counter(types)

        # 获取电影数量最多的前10个类型
        top_types = type_counts.most_common(10)

        # 创建DataFrame
        df_types = pd.DataFrame(top_types, columns=['类型', '电影数量'])

        # 绘制柱状图
        plt.figure(figsize=(10, 6))
        sns.barplot(x='电影数量', y='类型', data=df_types, palette='muted')
        plt.title('豆瓣Top250电影类型分布 (前10名)')
        plt.tight_layout()
        plt.savefig('type_distribution.png')
        plt.close()

        # 打印类型信息
        print("电影数量最多的类型 (前10名):")
        for movie_type, count in top_types:
            print(f"{movie_type}: {count}部电影")

    def analyze_rating_vs_votes(self):
        """分析评分与评价人数的关系"""
        plt.figure(figsize=(10, 6))
        sns.scatterplot(x='votes', y='rating', data=self.df, alpha=0.6)
        plt.title('豆瓣Top250电影评分与评价人数关系')
        plt.xlabel('评价人数')
        plt.ylabel('评分')
        plt.xscale('log')  # 使用对数坐标轴，因为评价人数差异很大
        plt.tight_layout()
        plt.savefig('rating_vs_votes.png')
        plt.close()

        # 计算相关系数
        correlation = self.df['rating'].corr(self.df['votes'])
        print(f"评分与评价人数的相关系数: {correlation:.2f}")

    def generate_report(self):
        """生成完整分析报告"""
        print("开始分析豆瓣Top250电影数据...")
        self.analyze_rating_distribution()
        self.analyze_director_works()
        self.analyze_year_distribution()
        self.analyze_country_distribution()
        self.analyze_movie_types()
        self.analyze_rating_vs_votes()
        print("分析完成！所有图表已保存为PNG文件。")


if __name__ == '__main__':
    analyzer = DoubanAnalysis()
    analyzer.generate_report()
