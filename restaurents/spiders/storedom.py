import scrapy
from restaurents.items import res_Item
from restaurents.dominos_xpath import PATHS
from scrapy.cmdline import execute

class burgerking_Spider(scrapy.Spider):
    name = "pizza"
    start_urls = ["https://www.dominos.co.in/store-location/"]

    def parse(self, response):
        yield from self.parse_city(response)

    def parse_city(self, response):
        state = None
        city_links = response.xpath('//ul[@class="citylist-ul"]//a[@class="citylink"]//@href').getall()

        for city in city_links:
            city_url = response.urljoin(city)
            yield response.follow(city_url, callback=self.parse_store, meta={"state": state, "city": city})

    def parse_store(self, response):
        outlets = response.xpath(PATHS["stores_xpath"])

        for store in outlets:
            item = res_Item()

            item["name"] = store.xpath(PATHS["brand_xpath"]).get()
            item["state"] = response.meta.get("state")
            item["city"] = response.meta.get("city")
            item["area"] = store.xpath(PATHS["area_xpath"]).get()

            full_address = store.xpath(PATHS["full_address_xpath"]).get()
            if full_address:
                item["address"] = full_address.split("PH.NO.")[0].strip()
            else:
                item["address"] = None

            item["pincode"] = None
            item["delivery"] = store.xpath(PATHS["delivery_time_xpath"]).get()
            item["phone"] = store.xpath(PATHS["contact_xpath"]).get()

            timings = store.xpath(PATHS["timing_xpath"]).get()
            item["timings"] = timings.strip() if timings else None

            item["map_url"] = None
            item["Menu_Url"] = store.xpath(PATHS["menu_url_xpath"]).get()

            yield item
if __name__ == '__main__':
    execute("scrapy crawl pizza".split())