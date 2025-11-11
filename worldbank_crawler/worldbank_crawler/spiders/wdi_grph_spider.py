import scrapy
from scrapy_playwright.page import PageMethod
import json

class WDIGraphSpider(scrapy.Spider):
    name = "wdi_graph_spider"
    allowed_domains = ["wdi.worldbank.org"]

    custom_settings = {
        'DOWNLOAD_HANDLERS': {
            "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
            "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
        },
        'TWISTED_REACTOR': "twisted.internet.asyncioreactor.AsyncioSelectorReactor",
        'ITEM_PIPELINES': {
            'worldbank_crawler.pipelines.GraphExportPipeline': 300,
        }
    }

    def start_requests(self):
        yield scrapy.Request(
            url="https://wdi.worldbank.org/tables",
            callback=self.parse,
            meta={
                "playwright": True,
                "playwright_include_page": True,
                "playwright_page_methods": [
                    PageMethod("wait_for_load_state", "networkidle"),
                    PageMethod("wait_for_timeout", 3000),
                ]
            },
            errback=self.errback_close_page,
        )

    async def parse(self, response):
        """Extrae Sections y Tables - SIMPLE"""
        page = response.meta["playwright_page"]
        
        try:
            await page.wait_for_selector("ul.mainTopics", timeout=15000)
            menu_items = await page.query_selector_all("ul.mainTopics > li")
            
            seen_urls = set()
            
            for idx, item in enumerate(menu_items):
                text_span = await item.query_selector("span.text")
                if not text_span:
                    continue
                    
                section_name = (await text_span.text_content()).strip()
                section_id = await item.get_attribute("sectionid")
                
                if not section_id:
                    continue
                
                # NODO: Section
                yield {
                    '_type': 'node',  # ← CLAVE: Identificador para el pipeline
                    'node_id': f"section_{section_id}",
                    'node_type': 'Section',
                    'label': section_name,
                    'properties': json.dumps({
                        'name': section_name,
                        'section_id': section_id,
                        'order': idx
                    })
                }
                
                await item.click()
                await page.wait_for_timeout(3000)
                
                try:
                    await page.wait_for_selector("a[href*='/table/']", timeout=10000)
                except:
                    self.logger.warning(f"No tables in section: {section_name}")
                    continue
                
                table_links = await page.query_selector_all("a[href*='/table/']")
                
                for table_idx, table_a in enumerate(table_links):
                    href = await table_a.get_attribute("href")
                    if not href:
                        continue
                        
                    table_name = (await table_a.text_content()).strip()
                    full_url = response.urljoin(href)
                    
                    if full_url in seen_urls:
                        continue
                    seen_urls.add(full_url)
                    
                    table_id = href.split('/table/')[-1]
                    
                    # NODO: Table
                    yield {
                        '_type': 'node',  # ← CLAVE
                        'node_id': f"table_{table_id}",
                        'node_type': 'Table',
                        'label': table_name,
                        'properties': json.dumps({
                            'name': table_name,
                            'table_id': table_id,
                            'url': full_url,
                            'order': table_idx
                        })
                    }
                    
                    # EDGE: Section → Table
                    yield {
                        '_type': 'edge',  # ← CLAVE
                        'edge_id': f"section_{section_id}_to_table_{table_id}",
                        'source_id': f"section_{section_id}",
                        'target_id': f"table_{table_id}",
                        'relationship_type': 'CONTAINS',
                        'properties': json.dumps({'order': table_idx})
                    }
                
                await page.wait_for_timeout(1000)
        
        finally:
            await page.close()
    
    async def errback_close_page(self, failure):
        page = failure.request.meta.get("playwright_page")
        if page:
            await page.close() 