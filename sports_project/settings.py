BOT_NAME = "sports_project"

SPIDER_MODULES = ["sports_project.spiders"]
NEWSPIDER_MODULE = "sports_project.spiders"

# Zyte API (JavaScript rendering)
ZYTE_API_ENABLED = True
DOWNLOADER_MIDDLEWARES = {
    "scrapy_zyte_api.ScrapyZyteAPIDownloaderMiddleware": 1000,
}

CONCURRENT_REQUESTS = 4
DOWNLOAD_TIMEOUT = 120

# Feeds (destination configured in Zyte UI or via job args)
