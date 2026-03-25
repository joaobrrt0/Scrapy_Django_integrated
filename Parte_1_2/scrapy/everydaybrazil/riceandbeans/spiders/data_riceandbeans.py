import scrapy


class DataRiceandbeansSpider(scrapy.Spider):
    name = "data_riceandbeans"
    allowed_domains = ["www.everydaybrazil.com"]
    start_urls = ["https://www.everydaybrazil.com/en/collections/arroz-feijao-e-graos"]

    def parse(self, response):
        
        produtos = response.css('li.productgrid--item')

        for produto in produtos:

            yield{
                'name' : produto.css('h2.productitem--title a::text').get(),
                'price' : produto.css('span.money[data-price]::text').get().strip(),
                'url' : produto.css('div.productitem--info a').attrib['href'],
                "brand" : produto.css('span.productitem--vendor a::text').get(),
                'description' : produto.css('div.productitem--description p::text').get(),

            }
