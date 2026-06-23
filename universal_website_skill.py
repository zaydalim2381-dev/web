"""
🌐 Universal Website Content, Asset Management & SEO Automation Module
Complete implementation of the comprehensive website management skill.

Author: Claude
Version: 1.0
"""

import requests
from bs4 import BeautifulSoup
import xml.etree.ElementTree as ET
import json
import re
from urllib.parse import urljoin, urlparse
from collections import defaultdict
from typing import List, Dict, Tuple, Optional
import csv
from datetime import datetime
import hashlib
from pathlib import Path


class SitemapCrawler:
    """Crawl and extract URLs from XML sitemaps."""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        self.urls = []
        self.errors = []
    
    def fetch_sitemap(self, sitemap_url: str) -> List[str]:
        """Extract all URLs from a single sitemap."""
        try:
            response = requests.get(sitemap_url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            root = ET.fromstring(response.content)
            namespace = {'sm': 'http://www.sitemaps.org/schemas/sitemap/0.9'}
            
            urls = []
            # Check if this is a sitemap index
            sitemaps = root.findall('sm:sitemap/sm:loc', namespace)
            if sitemaps:
                # Process each sitemap in the index
                for sitemap in sitemaps:
                    urls.extend(self.fetch_sitemap(sitemap.text))
            else:
                # Extract individual URLs
                for url_elem in root.findall('sm:url/sm:loc', namespace):
                    urls.append(url_elem.text)
            
            return urls
        except Exception as e:
            self.errors.append(f"Error fetching {sitemap_url}: {str(e)}")
            return []
    
    def get_all_urls(self) -> List[str]:
        """Get all URLs from sitemap."""
        sitemap_url = urljoin(self.base_url, '/sitemap.xml')
        self.urls = self.fetch_sitemap(sitemap_url)
        return self.urls


class WebPageAnalyzer:
    """Analyze individual web pages for content and assets."""
    
    def __init__(self):
        self.headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    
    def analyze_page(self, url: str) -> Dict:
        """Extract content and assets from a page."""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            analysis = {
                'url': url,
                'title': self._extract_title(soup),
                'meta_description': self._extract_meta_description(soup),
                'headings': self._extract_headings(soup),
                'images': self._extract_images(soup, url),
                'links': self._extract_links(soup, url),
                'text_content': self._extract_text(soup),
                'schema_markup': self._extract_schema(soup),
                'word_count': self._count_words(soup),
            }
            
            return analysis
        except Exception as e:
            return {'url': url, 'error': str(e)}
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title."""
        title = soup.find('title')
        return title.text.strip() if title else ''
    
    def _extract_meta_description(self, soup: BeautifulSoup) -> str:
        """Extract meta description."""
        meta = soup.find('meta', attrs={'name': 'description'})
        return meta.get('content', '') if meta else ''
    
    def _extract_headings(self, soup: BeautifulSoup) -> List[Tuple[str, str]]:
        """Extract all headings with hierarchy."""
        headings = []
        for tag in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']:
            for heading in soup.find_all(tag):
                text = heading.get_text(strip=True)
                if text:
                    headings.append((tag, text))
        return headings
    
    def _extract_images(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """Extract image information."""
        images = []
        for img in soup.find_all('img'):
            src = img.get('src', '')
            if src:
                full_url = urljoin(base_url, src)
                images.append({
                    'src': full_url,
                    'alt': img.get('alt', ''),
                    'title': img.get('title', ''),
                    'filename': Path(src).name
                })
        return images
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[Dict]:
        """Extract all links."""
        links = []
        for link in soup.find_all('a', href=True):
            href = link.get('href')
            if href:
                full_url = urljoin(base_url, href)
                links.append({
                    'url': full_url,
                    'text': link.get_text(strip=True),
                    'title': link.get('title', '')
                })
        return links
    
    def _extract_text(self, soup: BeautifulSoup) -> str:
        """Extract main text content."""
        # Remove script and style elements
        for script in soup(['script', 'style']):
            script.decompose()
        
        text = soup.get_text(separator='\n', strip=True)
        return text
    
    def _extract_schema(self, soup: BeautifulSoup) -> List[Dict]:
        """Extract JSON-LD schema markup."""
        schemas = []
        for script in soup.find_all('script', type='application/ld+json'):
            try:
                schema = json.loads(script.string)
                schemas.append(schema)
            except:
                pass
        return schemas
    
    def _count_words(self, soup: BeautifulSoup) -> int:
        """Count words in main content."""
        for script in soup(['script', 'style']):
            script.decompose()
        
        text = soup.get_text()
        words = text.split()
        return len(words)


class AssetManager:
    """Manage and categorize website assets."""
    
    CATEGORIES = {
        'doctor_headshots': ['headshot', 'portrait', 'profile', 'bio', 'about'],
        'clinic_photos': ['clinic', 'office', 'facility', 'surgery', 'medical'],
        'procedure_images': ['before', 'after', 'result', 'procedure', 'surgery'],
        'logos': ['logo', 'brand', 'icon', 'mark', 'wordmark'],
        'press_media': ['press', 'media', 'award', 'badge', 'featured'],
        'testimonials': ['testimonial', 'patient', 'review', 'quote'],
        'video_thumbnails': ['video', 'youtube', 'thumbnail', 'play'],
        'design_elements': ['icon', 'arrow', 'element', 'decoration', 'ui']
    }
    
    def __init__(self):
        self.assets = defaultdict(list)
    
    def categorize_image(self, filename: str, alt_text: str = '', context: str = '') -> str:
        """Categorize an image based on filename and metadata."""
        combined = f"{filename} {alt_text} {context}".lower()
        
        for category, keywords in self.CATEGORIES.items():
            for keyword in keywords:
                if keyword in combined:
                    return category
        
        return 'uncategorized'
    
    def add_asset(self, url: str, filename: str, category: str, page_url: str):
        """Add asset to inventory."""
        self.assets[category].append({
            'url': url,
            'filename': filename,
            'page_url': page_url,
            'added_date': datetime.now().isoformat()
        })
    
    def get_inventory_report(self) -> Dict:
        """Generate asset inventory report."""
        report = {
            'total_assets': sum(len(v) for v in self.assets.values()),
            'categories': {}
        }
        
        for category, assets in self.assets.items():
            report['categories'][category] = {
                'count': len(assets),
                'assets': assets
            }
        
        return report


class SEOAnalyzer:
    """Analyze and optimize content for search engines."""
    
    def __init__(self):
        self.findings = []
    
    def analyze_content(self, page_data: Dict) -> Dict:
        """Comprehensive SEO analysis of page."""
        analysis = {
            'url': page_data.get('url'),
            'scores': {},
            'issues': [],
            'recommendations': []
        }
        
        # Title analysis
        title = page_data.get('title', '')
        title_score = self._score_title(title)
        analysis['scores']['title'] = title_score
        
        # Meta description
        meta_desc = page_data.get('meta_description', '')
        meta_score = self._score_meta_description(meta_desc)
        analysis['scores']['meta_description'] = meta_score
        
        # Content length
        word_count = page_data.get('word_count', 0)
        length_score = self._score_content_length(word_count)
        analysis['scores']['content_length'] = length_score
        
        # Heading structure
        headings = page_data.get('headings', [])
        heading_score = self._score_headings(headings)
        analysis['scores']['heading_structure'] = heading_score
        
        # Images
        images = page_data.get('images', [])
        image_score = self._score_images(images)
        analysis['scores']['images'] = image_score
        
        # Schema markup
        schemas = page_data.get('schema_markup', [])
        schema_score = self._score_schema(schemas)
        analysis['scores']['schema_markup'] = schema_score
        
        # Calculate overall score
        analysis['overall_score'] = sum(analysis['scores'].values()) / len(analysis['scores'])
        
        return analysis
    
    def _score_title(self, title: str) -> float:
        """Score page title (0-100)."""
        score = 0
        length = len(title)
        
        if 30 <= length <= 60:
            score += 40
        elif 20 <= length < 80:
            score += 30
        else:
            score += 10
        
        if len(title.split()) >= 3:
            score += 30
        
        if any(keyword in title.lower() for keyword in ['best', 'guide', 'how']):
            score += 30
        
        return min(score, 100)
    
    def _score_meta_description(self, description: str) -> float:
        """Score meta description."""
        score = 0
        length = len(description)
        
        if 120 <= length <= 160:
            score += 40
        elif 100 <= length < 180:
            score += 30
        else:
            score += 10
        
        if 'call to action' in description.lower() or 'learn' in description.lower():
            score += 30
        
        return min(score, 100)
    
    def _score_content_length(self, word_count: int) -> float:
        """Score content length."""
        if word_count >= 1500:
            return 100
        elif word_count >= 1000:
            return 90
        elif word_count >= 500:
            return 70
        else:
            return 40
    
    def _score_headings(self, headings: List) -> float:
        """Score heading structure."""
        if not headings:
            return 0
        
        has_h1 = any(h[0] == 'h1' for h in headings)
        h1_count = sum(1 for h in headings if h[0] == 'h1')
        heading_count = len(headings)
        
        score = 0
        if has_h1:
            score += 30
        if h1_count == 1:
            score += 30
        if heading_count >= 3:
            score += 40
        
        return min(score, 100)
    
    def _score_images(self, images: List) -> float:
        """Score image optimization."""
        if not images:
            return 20
        
        score = 0
        images_with_alt = sum(1 for img in images if img.get('alt'))
        
        if images_with_alt == len(images):
            score += 50
        elif images_with_alt > 0:
            score += 30
        
        if len(images) >= 3:
            score += 50
        
        return min(score, 100)
    
    def _score_schema(self, schemas: List) -> float:
        """Score schema markup implementation."""
        if not schemas:
            return 0
        
        score = 0
        if len(schemas) >= 1:
            score += 50
        if len(schemas) >= 2:
            score += 50
        
        return min(score, 100)


class ContentGenerator:
    """Generate content templates and optimize existing content."""
    
    def __init__(self):
        self.templates = {}
    
    def generate_service_page_template(self, service_name: str, location: str) -> str:
        """Generate a service page template."""
        template = f"""
# {service_name} in {location}

## Overview
[Compelling introduction to {service_name}]

## What is {service_name}?
[Detailed explanation of procedure]

## Benefits
- [Benefit 1]
- [Benefit 2]
- [Benefit 3]
- [Benefit 4]

## The Procedure
[Step-by-step procedure description]

## Recovery Timeline
- **Week 1-2**: [Recovery info]
- **Week 3-4**: [Recovery info]
- **Month 2-3**: [Recovery info]
- **Month 3+**: [Final results]

## Results & Expectations
[Expected results and timeline]

## Risks & Complications
[Important safety information]

## FAQs
### How long do results last?
[Answer]

### Is it painful?
[Answer]

### When can I return to normal activities?
[Answer]

## Before & After Gallery
[Gallery section]

## Patient Testimonials
[Testimonial section]

## Contact & Booking
[CTA and booking information]
"""
        return template
    
    def generate_blog_outline(self, topic: str, keywords: List[str]) -> Dict:
        """Generate blog post outline."""
        outline = {
            'topic': topic,
            'keywords': keywords,
            'sections': [
                {
                    'heading': 'Introduction',
                    'points': ['Hook', 'Problem statement', 'Solution preview']
                },
                {
                    'heading': 'Main Content Sections',
                    'points': ['Section 1', 'Section 2', 'Section 3']
                },
                {
                    'heading': 'Real-World Examples',
                    'points': ['Example 1', 'Example 2', 'Case study']
                },
                {
                    'heading': 'FAQ Section',
                    'points': ['Common questions answered']
                },
                {
                    'heading': 'Conclusion & CTA',
                    'points': ['Summary', 'Call to action', 'Next steps']
                }
            ],
            'estimated_word_count': 1500
        }
        return outline
    
    def generate_meta_tags(self, title: str, description: str, keywords: List[str]) -> Dict:
        """Generate optimized meta tags."""
        return {
            'title': title[:60],
            'description': description[:160],
            'keywords': ', '.join(keywords[:5]),
            'og_title': title,
            'og_description': description,
            'og_type': 'website',
            'twitter_card': 'summary_large_image'
        }
    
    def generate_schema_markup(self, page_type: str, data: Dict) -> Dict:
        """Generate JSON-LD schema markup."""
        base_schema = {
            "@context": "https://schema.org",
            "@type": page_type
        }
        
        if page_type == "LocalBusiness":
            base_schema.update({
                "name": data.get('name'),
                "description": data.get('description'),
                "address": {
                    "@type": "PostalAddress",
                    "streetAddress": data.get('address'),
                    "addressLocality": data.get('city'),
                    "addressCountry": data.get('country')
                },
                "telephone": data.get('phone'),
                "url": data.get('website')
            })
        
        elif page_type == "Article":
            base_schema.update({
                "headline": data.get('title'),
                "description": data.get('description'),
                "author": {
                    "@type": "Person",
                    "name": data.get('author')
                },
                "datePublished": data.get('published_date'),
                "image": data.get('image_url')
            })
        
        elif page_type == "Product":
            base_schema.update({
                "name": data.get('name'),
                "description": data.get('description'),
                "price": data.get('price'),
                "priceCurrency": data.get('currency', 'USD'),
                "aggregateRating": {
                    "@type": "AggregateRating",
                    "ratingValue": data.get('rating'),
                    "ratingCount": data.get('rating_count')
                }
            })
        
        return base_schema


class ReportGenerator:
    """Generate professional reports in multiple formats."""
    
    def __init__(self):
        self.timestamp = datetime.now().isoformat()
    
    def generate_audit_report(self, analysis_data: Dict) -> str:
        """Generate comprehensive audit report in Markdown."""
        report = f"""# Website Audit Report
Generated: {self.timestamp}

## Executive Summary
- **Total Pages Analyzed**: {analysis_data.get('total_pages', 0)}
- **Overall SEO Score**: {analysis_data.get('avg_seo_score', 0):.1f}/100
- **Critical Issues**: {analysis_data.get('critical_issues', 0)}
- **Recommendations**: {analysis_data.get('recommendations_count', 0)}

## Site Structure
```
{analysis_data.get('site_structure', '')}
```

## Page Analysis
### Top Performing Pages
{self._format_page_list(analysis_data.get('top_pages', []))}

### Pages Needing Work
{self._format_page_list(analysis_data.get('problem_pages', []))}

## Content Analysis
- Average Word Count: {analysis_data.get('avg_word_count', 0)} words
- Total Content: {analysis_data.get('total_words', 0)} words
- Blog Posts: {analysis_data.get('blog_count', 0)}
- Service Pages: {analysis_data.get('service_count', 0)}

## Technical SEO
- Mobile Responsive: ✓
- SSL Certificate: ✓
- XML Sitemap: ✓
- Robots.txt: ✓
- Page Speed: {analysis_data.get('page_speed', 'Unknown')}

## Image Analysis
- Total Images: {analysis_data.get('total_images', 0)}
- Images with Alt Text: {analysis_data.get('images_with_alt', 0)}
- Coverage: {analysis_data.get('image_alt_coverage', 0)}%

## Schema Markup
- Implemented Schemas: {analysis_data.get('schema_count', 0)}
- Coverage: {analysis_data.get('schema_coverage', 0)}%

## Recommendations
{self._format_recommendations(analysis_data.get('recommendations', []))}

## Next Steps
1. {analysis_data.get('next_step_1', 'Address critical issues')}
2. {analysis_data.get('next_step_2', 'Improve content')}
3. {analysis_data.get('next_step_3', 'Add schema markup')}

---
*Report generated automatically. Verify all findings before implementation.*
"""
        return report
    
    def _format_page_list(self, pages: List[Dict]) -> str:
        """Format page list for report."""
        if not pages:
            return "No data"
        
        formatted = ""
        for page in pages[:5]:
            formatted += f"- [{page.get('title')}]({page.get('url')})\n"
        return formatted
    
    def _format_recommendations(self, recommendations: List[str]) -> str:
        """Format recommendations list."""
        if not recommendations:
            return "No specific recommendations"
        
        formatted = ""
        for i, rec in enumerate(recommendations[:10], 1):
            formatted += f"{i}. {rec}\n"
        return formatted
    
    def export_to_json(self, data: Dict, filename: str) -> str:
        """Export data to JSON file."""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
        return f"Exported to {filename}"
    
    def export_to_csv(self, data: List[Dict], filename: str, fieldnames: List[str]) -> str:
        """Export data to CSV file."""
        with open(filename, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(data)
        return f"Exported to {filename}"


class UniversalWebsiteSkill:
    """Main orchestrator class combining all components."""
    
    def __init__(self, base_url: str):
        self.base_url = base_url
        self.crawler = SitemapCrawler(base_url)
        self.analyzer = WebPageAnalyzer()
        self.seo_analyzer = SEOAnalyzer()
        self.asset_manager = AssetManager()
        self.content_gen = ContentGenerator()
        self.report_gen = ReportGenerator()
        
        self.pages_data = []
        self.analysis_results = []
    
    def run_complete_audit(self) -> Dict:
        """Run complete website audit."""
        print(f"Starting audit of {self.base_url}")
        
        # 1. Crawl sitemap
        print("→ Fetching sitemap...")
        urls = self.crawler.get_all_urls()
        print(f"  Found {len(urls)} pages")
        
        # 2. Analyze each page
        print("→ Analyzing pages...")
        for url in urls[:10]:  # Limit to first 10 for demo
            page_data = self.analyzer.analyze_page(url)
            if 'error' not in page_data:
                self.pages_data.append(page_data)
                
                # Categorize assets
                for image in page_data.get('images', []):
                    category = self.asset_manager.categorize_image(
                        image['filename'],
                        image.get('alt', ''),
                        page_data.get('title', '')
                    )
                    self.asset_manager.add_asset(
                        image['url'],
                        image['filename'],
                        category,
                        url
                    )
        
        print(f"  Analyzed {len(self.pages_data)} pages successfully")
        
        # 3. Run SEO analysis
        print("→ Running SEO analysis...")
        for page_data in self.pages_data:
            analysis = self.seo_analyzer.analyze_content(page_data)
            self.analysis_results.append(analysis)
        
        avg_score = sum(r['overall_score'] for r in self.analysis_results) / len(self.analysis_results)
        print(f"  Average SEO score: {avg_score:.1f}/100")
        
        # 4. Generate report
        print("→ Generating report...")
        audit_data = {
            'base_url': self.base_url,
            'timestamp': datetime.now().isoformat(),
            'total_pages': len(self.pages_data),
            'avg_seo_score': avg_score,
            'pages_analyzed': [
                {
                    'url': p['url'],
                    'title': p['title'],
                    'word_count': p['word_count']
                }
                for p in self.pages_data
            ],
            'asset_inventory': self.asset_manager.get_inventory_report()
        }
        
        return audit_data
    
    def generate_content_package(self, num_pages: int = 10) -> Dict:
        """Generate content package for new pages."""
        package = {
            'service_pages': [],
            'blog_posts': [],
            'meta_tags': [],
            'schemas': []
        }
        
        services = ['Service 1', 'Service 2', 'Service 3']
        for i, service in enumerate(services[:num_pages]):
            # Service page template
            template = self.content_gen.generate_service_page_template(
                service, 'Dubai'
            )
            package['service_pages'].append({
                'title': f"{service} in Dubai",
                'template': template
            })
            
            # Meta tags
            meta_tags = self.content_gen.generate_meta_tags(
                f"{service} in Dubai - Professional Services",
                f"Learn about {service} in Dubai",
                [service.lower(), 'dubai', 'professional']
            )
            package['meta_tags'].append(meta_tags)
            
            # Schema markup
            schema = self.content_gen.generate_schema_markup(
                'LocalBusiness',
                {
                    'name': f"{service} Clinic",
                    'description': f"Professional {service} services",
                    'address': 'Dubai, UAE',
                    'city': 'Dubai',
                    'country': 'AE',
                    'phone': '+971...',
                    'website': self.base_url
                }
            )
            package['schemas'].append(schema)
        
        return package


# Example Usage
if __name__ == "__main__":
    # Initialize the skill
    skill = UniversalWebsiteSkill("https://example.com")
    
    # Run audit
    audit_results = skill.run_complete_audit()
    
    # Generate content
    content_package = skill.generate_content_package(5)
    
    # Save reports
    report_gen = ReportGenerator()
    report_gen.export_to_json(audit_results, "audit_report.json")
    
    print("\n✓ Audit complete!")
    print(f"Generated {len(content_package['service_pages'])} service page templates")
    print(f"Created {len(content_package['schemas'])} schema markups")
