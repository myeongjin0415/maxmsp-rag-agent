#!/usr/bin/env python3
"""데이터 품질 분석 스크립트"""
import json
from pathlib import Path

def analyze():
    with open('data/raw/max9_docs.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    print('='*60)
    print('📊 MaxMSP 문서 크롤링 결과 분석')
    print('='*60)
    print(f"총 문서 수: {data['total_documents']}")
    print(f"버전: {data['version']}")
    print(f"소스 URL: {data['base_url']}")
    print()

    # 카테고리별 분석
    categories = {}
    total_content_len = 0
    total_code_blocks = 0
    titles = []
    short_docs = 0
    
    for doc in data['documents']:
        cat = doc['category']
        categories[cat] = categories.get(cat, 0) + 1
        content_len = len(doc['content'])
        total_content_len += content_len
        total_code_blocks += len(doc['code_blocks'])
        titles.append(doc['title'])
        if content_len < 200:
            short_docs += 1

    print('📂 카테고리별 문서 수:')
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f'   {cat}: {count}개')

    num_docs = len(data['documents'])
    print()
    print(f"📝 평균 문서 길이: {total_content_len // num_docs:,} 글자")
    print(f"💻 총 코드 블록 수: {total_code_blocks}개")
    print(f"⚠️  짧은 문서 (200자 미만): {short_docs}개")
    print()
    print('📄 샘플 문서 제목 (처음 15개):')
    for title in titles[:15]:
        display = title[:55] + '...' if len(title) > 55 else title
        print(f'   • {display}')
    
    print()
    print('='*60)
    print('✅ 데이터 품질 평가')
    print('='*60)
    
    quality_score = 0
    
    # 문서 수 평가
    if num_docs >= 400:
        print("✅ 문서 수: 충분함 (400개 이상)")
        quality_score += 25
    elif num_docs >= 200:
        print("⚠️  문서 수: 적당함 (200-400개)")
        quality_score += 15
    else:
        print("❌ 문서 수: 부족함 (200개 미만)")
    
    # 평균 길이 평가
    avg_len = total_content_len // num_docs
    if avg_len >= 1000:
        print("✅ 평균 문서 길이: 양호 (1000자 이상)")
        quality_score += 25
    elif avg_len >= 500:
        print("⚠️  평균 문서 길이: 적당함 (500-1000자)")
        quality_score += 15
    else:
        print("❌ 평균 문서 길이: 짧음 (500자 미만)")
    
    # 카테고리 다양성
    if len(categories) >= 3:
        print("✅ 카테고리 다양성: 양호")
        quality_score += 25
    else:
        print("⚠️  카테고리 다양성: 개선 필요")
        quality_score += 10
    
    # 짧은 문서 비율
    short_ratio = short_docs / num_docs
    if short_ratio < 0.1:
        print("✅ 짧은 문서 비율: 양호 (10% 미만)")
        quality_score += 25
    elif short_ratio < 0.3:
        print("⚠️  짧은 문서 비율: 적당함 (10-30%)")
        quality_score += 15
    else:
        print("❌ 짧은 문서 비율: 높음 (30% 이상)")
    
    print()
    print(f"🏆 총 품질 점수: {quality_score}/100")
    
    if quality_score >= 80:
        print("📈 평가: 우수 - RAG에 적합한 데이터셋")
    elif quality_score >= 60:
        print("📊 평가: 양호 - 사용 가능한 수준")
    else:
        print("📉 평가: 개선 필요")

if __name__ == "__main__":
    analyze()
