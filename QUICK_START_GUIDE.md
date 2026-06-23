# 🚀 Universal Website Skill - Quick Start Guide

**Complete guide to implementing website auditing, content generation, and SEO optimization in your projects.**

---

## Installation & Setup

### Prerequisites
```bash
# Python 3.8+
python --version

# Install dependencies
pip install requests beautifulsoup4 lxml opencv-python pillow pandas
pip install python-docx reportlab  # For advanced features
```

### Quick Setup
```python
from universal_website_skill import UniversalWebsiteSkill

# Initialize
skill = UniversalWebsiteSkill("https://drsanjayparashar.ae")

# Run audit
results = skill.run_complete_audit()
```

---

## 5-Minute Quick Tasks

### Task 1: Audit Any Website
```python
from universal_website_skill import SitemapCrawler, WebPageAnalyzer

# Crawl and analyze
crawler = SitemapCrawler("https://example.com")
urls = crawler.get_all_urls()

analyzer = WebPageAnalyzer()
for url in urls[:5]:
    page_data = analyzer.analyze_page(url)
    print(f"{page_data['title']} - {page_data['word_count']} words")
```

### Task 2: Extract All Images from Website
```python
from universal_website_skill import WebPageAnalyzer, AssetManager

analyzer = WebPageAnalyzer()
asset_mgr = AssetManager()

page_data = analyzer.analyze_page("https://example.com/service")

for image in page_data['images']:
    category = asset_mgr.categorize_image(
        image['filename'],
        image.get('alt', '')
    )
    print(f"{image['filename']} → {category}")
```

### Task 3: Analyze SEO of a Page
```python
from universal_website_skill import WebPageAnalyzer, SEOAnalyzer

analyzer = WebPageAnalyzer()
seo_analyzer = SEOAnalyzer()

page_data = analyzer.analyze_page("https://example.com/service")
analysis = seo_analyzer.analyze_content(page_data)

print(f"Overall SEO Score: {analysis['overall_score']:.1f}/100")
for metric, score in analysis['scores'].items():
    print(f"  {metric}: {score:.1f}")
```

### Task 4: Generate Service Page Template
```python
from universal_website_skill import ContentGenerator

gen = ContentGenerator()

template = gen.generate_service_page_template(
    service_name="VASER Liposuction",
    location="Dubai"
)

print(template)
```

### Task 5: Generate Meta Tags & Schema Markup
```python
from universal_website_skill import ContentGenerator

gen = ContentGenerator()

# Meta tags
meta = gen.generate_meta_tags(
    title="VASER Liposuction in Dubai by Dr. Sanjay",
    description="Advanced HD VASER liposculpture procedures in Dubai",
    keywords=["vaser liposuction", "dubai", "hd lipo"]
)

# Schema markup
schema = gen.generate_schema_markup(
    page_type="LocalBusiness",
    data={
        'name': 'Cocoona Clinic Dubai',
        'description': 'Elite cosmetic surgery clinic',
        'address': 'Villa 898, Al Wasl Road',
        'city': 'Dubai',
        'country': 'AE',
        'phone': '+971-800-362636',
        'website': 'https://cocoona.ae'
    }
)

print(json.dumps(schema, indent=2))
```

---

## Real-World Workflows

### Workflow A: Competitor Analysis (30 minutes)
```python
from universal_website_skill import UniversalWebsiteSkill
import json

# Analyze top 3 competitors
competitors = [
    "https://adnan-tahir.com",
    "https://competitor1.ae",
    "https://competitor2.ae"
]

for site in competitors:
    skill = UniversalWebsiteSkill(site)
    results = skill.run_complete_audit()
    
    # Save results
    with open(f"{site.split('//')[1]}_audit.json", 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"✓ Audited {site}")

# Compare
print("\nComparison Summary:")
print(f"- Website 1: {results1['total_pages']} pages, {results1['avg_seo_score']:.1f} SEO score")
print(f"- Website 2: {results2['total_pages']} pages, {results2['avg_seo_score']:.1f} SEO score")
```

### Workflow B: Content Generation for New Site (1 hour)
```python
from universal_website_skill import ContentGenerator, ReportGenerator
import json

gen = ContentGenerator()
report_gen = ReportGenerator()

# Define services
services = [
    "VASER Liposuction",
    "Rhinoplasty",
    "Breast Augmentation",
    "Facelift",
    "Lipoabdominoplasty"
]

content_package = {
    'pages': [],
    'meta_tags': [],
    'schemas': [],
    'blog_outlines': []
}

for service in services:
    # Service page
    template = gen.generate_service_page_template(service, "Dubai")
    content_package['pages'].append({
        'title': f"{service} in Dubai",
        'content': template
    })
    
    # Meta tags
    meta = gen.generate_meta_tags(
        f"{service} in Dubai",
        f"Expert {service} procedures by Dr. Sanjay in Dubai",
        [service.lower(), "dubai", "surgery"]
    )
    content_package['meta_tags'].append(meta)
    
    # Schema
    schema = gen.generate_schema_markup("LocalBusiness", {
        'name': f'{service} Clinic',
        'description': f'Professional {service} services in Dubai',
        'address': 'Dubai, UAE',
        'city': 'Dubai',
        'country': 'AE',
        'phone': '+971-800-362636',
        'website': 'https://cocoona.ae'
    })
    content_package['schemas'].append(schema)
    
    # Blog outline
    blog = gen.generate_blog_outline(
        f"Complete Guide to {service}",
        [service.lower(), "before and after", "recovery"]
    )
    content_package['blog_outlines'].append(blog)

# Export
report_gen.export_to_json(content_package, "content_package.json")
print("✓ Generated content for 5 services")
print(f"  - Page templates: {len(content_package['pages'])}")
print(f"  - Meta tags: {len(content_package['meta_tags'])}")
print(f"  - Schemas: {len(content_package['schemas'])}")
print(f"  - Blog outlines: {len(content_package['blog_outlines'])}")
```

### Workflow C: Image Audit & Organization (45 minutes)
```python
from universal_website_skill import SitemapCrawler, WebPageAnalyzer, AssetManager
from pathlib import Path
import os

crawler = SitemapCrawler("https://adnan-tahir.com")
urls = crawler.get_all_urls()

analyzer = WebPageAnalyzer()
asset_mgr = AssetManager()

# Create directories
for category in asset_mgr.CATEGORIES:
    Path(f"assets/{category}").mkdir(parents=True, exist_ok=True)

# Process all pages
print(f"Processing {len(urls)} pages...")
for url in urls:
    try:
        page_data = analyzer.analyze_page(url)
        
        for image in page_data.get('images', []):
            # Categorize
            category = asset_mgr.categorize_image(
                image['filename'],
                image.get('alt', ''),
                page_data.get('title', '')
            )
            
            # Add to inventory
            asset_mgr.add_asset(
                image['url'],
                image['filename'],
                category,
                url
            )
    except:
        pass

# Generate inventory report
inventory = asset_mgr.get_inventory_report()
print(f"\n✓ Asset Audit Complete:")
print(f"  Total assets: {inventory['total_assets']}")
for category, data in inventory['categories'].items():
    print(f"  - {category}: {data['count']} images")
```

### Workflow D: SEO Optimization Analysis (1 hour)
```python
from universal_website_skill import SitemapCrawler, WebPageAnalyzer, SEOAnalyzer, ReportGenerator
import json

crawler = SitemapCrawler("https://example.com")
urls = crawler.get_all_urls()

analyzer = WebPageAnalyzer()
seo_analyzer = SEOAnalyzer()
report_gen = ReportGenerator()

# Analyze all pages
print(f"Analyzing {len(urls)} pages for SEO...")
analysis_results = []

for url in urls[:20]:  # Limit for demo
    page_data = analyzer.analyze_page(url)
    if 'error' not in page_data:
        analysis = seo_analyzer.analyze_content(page_data)
        analysis_results.append(analysis)

# Calculate statistics
avg_score = sum(r['overall_score'] for r in analysis_results) / len(analysis_results)

# Identify top and bottom performers
sorted_results = sorted(analysis_results, key=lambda x: x['overall_score'], reverse=True)
top_pages = [{'url': r['url'], 'score': r['overall_score']} for r in sorted_results[:3]]
problem_pages = [{'url': r['url'], 'score': r['overall_score']} for r in sorted_results[-3:]]

# Generate report
audit_data = {
    'total_pages': len(analysis_results),
    'avg_seo_score': avg_score,
    'top_pages': top_pages,
    'problem_pages': problem_pages
}

report = report_gen.generate_audit_report(audit_data)
report_gen.export_to_json(analysis_results, "seo_analysis.json")

print(f"\n✓ SEO Analysis Complete:")
print(f"  Average Score: {avg_score:.1f}/100")
print(f"  Top Performer: {top_pages[0]['url']} ({top_pages[0]['score']:.1f})")
print(f"  Needs Work: {problem_pages[0]['url']} ({problem_pages[0]['score']:.1f})")
```

---

## Practical Examples

### Example 1: Complete Clinic Website Blueprint
```python
from universal_website_skill import ContentGenerator, ReportGenerator
import json

gen = ContentGenerator()
report_gen = ReportGenerator()

# Define clinic
CLINIC = {
    'name': 'Dr. Sanjay Parashar',
    'location': 'Dubai',
    'specialties': ['Plastic Surgery', 'Cosmetic Surgery'],
    'services': [
        'VASER Liposuction',
        'Rhinoplasty',
        'Breast Augmentation',
        'Facelift',
        'Lipoabdominoplasty',
        'Blepharoplasty',
        'Hair Transplant',
        'Body Contouring'
    ]
}

blueprint = {
    'clinic': CLINIC,
    'pages': {
        'service_pages': [],
        'blog_posts': [],
        'meta_tags': [],
        'schemas': []
    }
}

# Generate content for each service
for service in CLINIC['services']:
    # Service page
    page = gen.generate_service_page_template(service, CLINIC['location'])
    blueprint['pages']['service_pages'].append({
        'name': service,
        'url': f"/{service.lower().replace(' ', '-')}",
        'content': page
    })
    
    # Meta tags
    meta = gen.generate_meta_tags(
        f"{service} in {CLINIC['location']} by {CLINIC['name']}",
        f"Expert {service} surgery by {CLINIC['name']} in {CLINIC['location']}",
        [service.lower(), CLINIC['location'].lower(), 'surgery']
    )
    blueprint['pages']['meta_tags'].append(meta)
    
    # Schema
    schema = gen.generate_schema_markup("LocalBusiness", {
        'name': CLINIC['name'],
        'description': f"{CLINIC['name']}: {', '.join(CLINIC['specialties'])}",
        'address': 'Dubai, UAE',
        'city': CLINIC['location'],
        'country': 'AE',
        'phone': '+971-800-362636',
        'website': 'https://drsanjayparashar.ae'
    })
    blueprint['pages']['schemas'].append(schema)

# Save blueprint
report_gen.export_to_json(blueprint, "clinic_blueprint.json")
print(f"✓ Created complete clinic blueprint:")
print(f"  - {len(blueprint['pages']['service_pages'])} service pages")
print(f"  - {len(CLINIC['services'])} service descriptions")
print(f"  - {len(blueprint['pages']['schemas'])} schema markups")
```

### Example 2: Blog Post Content Generator
```python
from universal_website_skill import ContentGenerator

gen = ContentGenerator()

# Blog topics with SEO keywords
blog_topics = [
    ("Benefits of VASER Liposuction", ["vaser lipo", "liposuction benefits", "body contouring"]),
    ("Rhinoplasty Recovery Timeline", ["rhinoplasty recovery", "nose surgery", "after care"]),
    ("Before and After: Real Results", ["transformation", "patient results", "cosmetic surgery"]),
    ("Choosing Your Surgeon", ["surgeon selection", "qualifications", "expertise"]),
    ("Cost of Cosmetic Surgery in Dubai", ["cosmetic surgery cost", "pricing", "payment plans"])
]

blog_package = {
    'posts': []
}

for topic, keywords in blog_topics:
    outline = gen.generate_blog_outline(topic, keywords)
    meta = gen.generate_meta_tags(topic, f"Learn about {topic}", keywords)
    
    blog_package['posts'].append({
        'title': topic,
        'outline': outline,
        'meta_tags': meta,
        'keyword_focus': keywords[0]
    })

# Save
import json
with open("blog_topics.json", 'w') as f:
    json.dump(blog_package, f, indent=2)

print(f"✓ Generated {len(blog_package['posts'])} blog post outlines")
for post in blog_package['posts']:
    print(f"  - {post['title']}")
```

### Example 3: Competitive Intelligence Report
```python
from universal_website_skill import SitemapCrawler, WebPageAnalyzer, SEOAnalyzer
import json

# Compare your site vs competitor
sites_to_compare = {
    'your_site': 'https://drsanjayparashar.ae',
    'competitor_1': 'https://adnan-tahir.com',
    'competitor_2': 'https://competitor2.ae'
}

comparison_data = {}

for site_name, url in sites_to_compare.items():
    print(f"Analyzing {site_name}...")
    
    crawler = SitemapCrawler(url)
    urls = crawler.get_all_urls()
    
    analyzer = WebPageAnalyzer()
    seo_analyzer = SEOAnalyzer()
    
    total_words = 0
    avg_score = 0
    image_count = 0
    
    for url in urls[:20]:  # Sample first 20
        try:
            page_data = analyzer.analyze_page(url)
            if 'error' not in page_data:
                analysis = seo_analyzer.analyze_content(page_data)
                total_words += page_data.get('word_count', 0)
                avg_score += analysis['overall_score']
                image_count += len(page_data.get('images', []))
        except:
            pass
    
    comparison_data[site_name] = {
        'total_pages': len(urls),
        'sampled_pages': min(20, len(urls)),
        'avg_seo_score': avg_score / min(20, len(urls)),
        'total_content_words': total_words,
        'total_images': image_count
    }

# Generate comparison report
print("\n=== COMPETITIVE ANALYSIS ===")
print(f"\n{'Site':<20} {'Pages':<10} {'SEO Score':<12} {'Avg Words':<12} {'Images':<10}")
print("-" * 60)

for site_name, data in comparison_data.items():
    avg_words = data['total_content_words'] // max(1, data['sampled_pages'])
    print(f"{site_name:<20} {data['total_pages']:<10} {data['avg_seo_score']:<12.1f} {avg_words:<12} {data['total_images']:<10}")
```

---

## Advanced Usage

### Custom Asset Categorization
```python
from universal_website_skill import AssetManager

class MedicalAssetManager(AssetManager):
    CATEGORIES = {
        'doctor_photos': ['doctor', 'surgeon', 'md', 'specialist'],
        'before_after': ['before', 'after', 'result', 'transformation'],
        'procedure_images': ['surgery', 'procedure', 'incision', 'technique'],
        'patient_testimonials': ['patient', 'testimonial', 'review', 'result'],
        'clinic_facility': ['clinic', 'facility', 'operating', 'room', 'medical'],
        'certificates': ['certificate', 'credential', 'diploma', 'license'],
        'press_awards': ['award', 'press', 'media', 'featured', 'featured']
    }

# Use it
medical_mgr = MedicalAssetManager()
category = medical_mgr.categorize_image("dr-sanjay-profile.jpg")
```

### Multi-Language Content Generation
```python
from universal_website_skill import ContentGenerator

gen = ContentGenerator()

# Generate for multiple languages
languages = ['en', 'ar', 'fr', 'de']

for lang in languages:
    template = gen.generate_service_page_template(
        "VASER Liposuction",
        "Dubai"
    )
    
    # Add language meta tag
    with open(f"service_{lang}.md", 'w') as f:
        f.write(f"<!-- language: {lang} -->\n")
        f.write(template)
```

### Scheduled Site Monitoring
```python
import schedule
import time
from universal_website_skill import UniversalWebsiteSkill

def monitor_site():
    skill = UniversalWebsiteSkill("https://example.com")
    results = skill.run_complete_audit()
    
    # Save with timestamp
    from datetime import datetime
    filename = f"audits/{datetime.now().date()}_audit.json"
    skill.report_gen.export_to_json(results, filename)
    print(f"✓ Audit saved: {filename}")

# Run daily at 2 AM
schedule.every().day.at("02:00").do(monitor_site)

# Keep scheduler running
while True:
    schedule.run_pending()
    time.sleep(60)
```

---

## Troubleshooting

### Issue: 403 Forbidden when scraping
```python
# Solution: Update headers
from universal_website_skill import WebPageAnalyzer

analyzer = WebPageAnalyzer()
analyzer.headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}
```

### Issue: Large XML sitemaps timeout
```python
# Solution: Add timeout and retry
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def requests_retry_session():
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=0.5)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session

crawler = SitemapCrawler("https://example.com")
crawler.requests_session = requests_retry_session()
```

### Issue: Out of memory with large image downloads
```python
# Solution: Process in batches
from universal_website_skill import WebPageAnalyzer

analyzer = WebPageAnalyzer()
urls = [...]

batch_size = 50
for i in range(0, len(urls), batch_size):
    batch = urls[i:i+batch_size]
    for url in batch:
        # Process
        pass
    # Clean memory
    import gc
    gc.collect()
```

---

## Performance Tips

1. **Cache Responses**: Store HTTP responses to avoid re-downloading
2. **Batch Processing**: Process 50-100 pages at a time
3. **Parallel Processing**: Use ThreadPoolExecutor for URL crawling
4. **Compress Images**: Auto-compress downloaded images to WebP
5. **Database Storage**: Use SQLite for large datasets instead of JSON
6. **Rate Limiting**: Add 2-5 second delays between requests
7. **Selective Crawling**: Use robots.txt to avoid restricted areas

---

## Next Steps

1. **Try Example 1**: Clone and run the complete clinic blueprint
2. **Build Custom Solution**: Adapt the code for your specific domain
3. **Integrate with Tools**: Connect to CMS, SEO tools, analytics
4. **Automate Workflows**: Schedule regular audits and reports
5. **Expand Content**: Use generated templates as starting point

---

## Support & Resources

- **Documentation**: See SKILL.md for complete reference
- **Code**: `universal_website_skill.py` for all classes
- **Examples**: This file contains 15+ practical examples
- **Community**: Share workflows and improvements

---

**Happy building! 🚀**
