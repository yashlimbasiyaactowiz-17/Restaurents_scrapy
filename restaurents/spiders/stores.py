import scrapy
from restaurents.items import res_Item
import re

class burgerking_Spider(scrapy.Spider):
    name = "burger"
    start_urls = ["https://stores.burgerking.in/"]

    def parse(self, response):
        state_links = response.xpath('//select[@id="OutletState"]/option[@value != ""]/@value').getall()
        for state in state_links:
            state_url = response.urljoin(f"/location/{state}")
            yield response.follow(state_url, callback=self.parse_city, meta={"state": state})

    def parse_city(self, response):
        state = response.meta["state"]
        city_links = response.xpath('//select[@id="OutletCity"]/option[@value != ""]/@value').getall()
        for city in city_links:
            city_url = response.urljoin(f"/location/{state}/{city}")
            yield response.follow(city_url, callback=self.parse_store, meta={"state": state, "city": city})

    def parse_store(self, response):
        state = response.meta.get("state")
        city = response.meta.get("city")
        outlets = response.xpath('//div[@class="store-info-box"]')

        for stores in outlets:
            item = res_Item()

            item["name"] = "Burger King"
            item["state"] = state.title() if state else None
            item["city"] = city.title() if city else None
            address = stores.xpath(".//li[contains(@class,'outlet-address')]//text()").getall()
            address = " ".join(a.strip() for a in address if a.strip())
            pincode = re.search(r'\b(\d{6})\b', address)
            item["area"] = None
            item["address"] = address
            item["pincode"] = pincode.group(1) if pincode else None
            item["delivery"] = None
            phone = stores.xpath('string(.//li[contains(@class,"outlet-phone")]//a/text())').get()
            item["phone"] = phone.strip() if phone else None
            timings = stores.xpath('string(.//li[contains(@class,"outlet-timings")]//span/text())').get()
            item["timings"] = timings.strip() if timings else None
            map_url = stores.xpath('.//a[contains(@class,"btn-direction")]/@href').get()
            item["map_url"] = map_url
            item["Menu_Url"] = None

            yield item
