import scrapy


class res_Item(scrapy.Item):
    name = scrapy.Field()
    state = scrapy.Field()
    city = scrapy.Field()
    area = scrapy.Field()
    address = scrapy.Field()
    pincode = scrapy.Field()
    delivery = scrapy.Field()
    phone = scrapy.Field()
    timings = scrapy.Field()
    map_url = scrapy.Field()
    Menu_Url = scrapy.Field()