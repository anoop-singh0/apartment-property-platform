# import json
# import re
# import time
# import random
# from bs4 import BeautifulSoup
# from selenium import webdriver
# from selenium.webdriver.common.by import By
# from selenium.webdriver.chrome.options import Options


# def delay(seconds):
#     time.sleep(seconds)


# def clean_text(text):
#     return re.sub(r'\s+', ' ', text).strip() if text else ''


# def slow_scroll(driver, step=500, delay_sec=0.5):
#     scroll_height = driver.execute_script("return document.body.scrollHeight")
#     for i in range(0, scroll_height, step):
#         driver.execute_script(f"window.scrollTo(0, {i});")
#         time.sleep(delay_sec)


# def get_detailed_listing_info(driver, url):
#     try:
#         driver.execute_script("window.open('');")
#         driver.switch_to.window(driver.window_handles[-1])
#         print(f"  Navigating to {url}")
#         driver.get(url)
#         delay(2)
#         slow_scroll(driver)
#         delay(2)
#         soup = BeautifulSoup(driver.page_source, 'html.parser')
#         driver.close()
#         driver.switch_to.window(driver.window_handles[0])

#         def get_text(selector, parent=soup):
#             el = parent.select_one(selector)
#             return clean_text(el.get_text()) if el else ''

#         def get_text_array(selector, parent=soup):
#             return [clean_text(el.get_text()) for el in parent.select(selector) if clean_text(el.get_text())]

#         property_info = {
#             'name': get_text('.propertyName, .communityName, .propertyTitle'),
#             'address': get_text('.propertyAddress, .propertyAddressContainer'),
#             'phone': get_text('.phoneNumber, .contactPhone'),
#             'description': get_text('.descriptionSection, .propertyDescription'),
#         }

#         floor_plans = []
#         for plan in soup.select('.pricingGridItem, .hasUnitGrid, .unitContainer, .unitGrid, .rentGridItem, .rentalGridItem'):
#             name = get_text('.priceBedRangeLabel, .modelName, .unitLabel, .modelLabel, .bedRangeLabel, .unitNumber, h3', plan)
#             price = get_text('.rentLabel, .pricing, .price, .rentDisplay, .rent', plan)
#             details = get_text('.detailsLabel, .specs, .details', plan)

#             beds = re.search(r'(\d+)\s*bed', details, re.I)
#             baths = re.search(r'(\d+(?:\.\d+)?)\s*bath', details, re.I)
#             sqft = re.search(r'(\d+(?:\s*[–-]\s*\d+)?)\s*sq\s*ft', details, re.I)

#             features = get_text_array('.amenityItem, .feature, .unitFeature, .featureList li, .features li, .amenityList li, .unitDetails li', plan)

#             if name and price:
#                 floor_plans.append({
#                     'name': name,
#                     'price': price,
#                     'beds': beds.group(1) if beds else '',
#                     'baths': baths.group(1) if baths else '',
#                     'sqft': sqft.group(1) if sqft else '',
#                     'availability': get_text('.availabilityInfo, .available, .availabilityDisplay, .availabilityItem', plan),
#                     'features': features
#                 })

#         amenities = {}
#         for category in soup.select('.amenitiesSection h3, .amenityContainer h3, .amenitiesGroup h3'):
#             category_name = clean_text(category.get_text())
#             next_sibling = category.find_next_sibling()
#             if next_sibling:
#                 items = get_text_array('li', next_sibling)
#                 if items:
#                     amenities[category_name] = items

#         if not amenities:
#             all_items = get_text_array('.amenitiesSection li, .amenityContainer li, .amenitiesGroup li')
#             if all_items:
#                 amenities['All Amenities'] = all_items

#         return {
#             'propertyInfo': property_info,
#             'floorPlans': floor_plans,
#             'amenities': amenities
#         }

#     except Exception as e:
#         print(f"  Error getting detailed info: {str(e)}")
#         try:
#             driver.close()
#             driver.switch_to.window(driver.window_handles[0])
#         except:
#             pass
#         return None


# def scrape_apartments_dot_com():
#     options = Options()
#     # options.add_argument('--headless')  # Enable for headless mode
#     options.add_argument('--disable-blink-features=AutomationControlled')
#     options.add_argument('--disable-gpu')
#     options.add_argument('--window-size=1440,900')
#     options.add_argument('--no-sandbox')
#     options.add_argument('--disable-dev-shm-usage')

#     driver = webdriver.Chrome(options=options)
#     driver.set_page_load_timeout(30)

#     all_listings = []
#     successful_scrapes = 0
#     failed_scrapes = 0

#     try:
#         print('Starting to scrape apartments.com...')
#         search_url = 'https://www.apartments.com/san-diego-ca-92122/'
#         driver.get(search_url)
#         slow_scroll(driver)
#         soup = BeautifulSoup(driver.page_source, 'html.parser')
#         listings = []

#         for prop in soup.select('.property-info'):
#             name_el = prop.select_one('.property-link')
#             name = clean_text(name_el.get_text()) if name_el else ''
#             url = name_el['href'] if name_el and name_el.has_attr('href') else ''
#             if name and url:
#                 listings.append({'name': name, 'url': url})

#         print(f'Found {len(listings)} total listings')

#         for i, listing in enumerate(listings):
#             print(f'\nProcessing listing {i + 1}/{len(listings)}: {listing["name"]}')
#             detailed_info = get_detailed_listing_info(driver, listing["url"])

#             if detailed_info:
#                 listing['details'] = detailed_info
#                 successful_scrapes += 1
#                 all_listings.append(listing)
#                 print('  Floor Plans found:', len(detailed_info['floorPlans']))
#                 if detailed_info['amenities']:
#                     print('  Amenity categories:', len(detailed_info['amenities']))
#             else:
#                 failed_scrapes += 1
#                 print('  Failed to get details for this listing')

#             if i < len(listings) - 1:
#                 wait_time = 1 + random.random()
#                 print(f'  Waiting {round(wait_time, 2)} seconds before next listing...')
#                 delay(wait_time)

#         with open('apartments_listings_detailed.json', 'w') as f:
#             json.dump(all_listings, f, indent=2)

#         print('\nScraping completed!')
#         print(f'Successfully scraped: {successful_scrapes} listings')
#         print(f'Failed to scrape: {failed_scrapes} listings')

#     finally:
#         driver.quit()


# if __name__ == "__main__":
#     scrape_apartments_dot_com()


import json
import re
import time
import random
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options


def delay(seconds):
    time.sleep(seconds)


def clean_text(text):
    return re.sub(r'\s+', ' ', text).strip() if text else ''


def slow_scroll(driver, step=500, delay_sec=0.5):
    scroll_height = driver.execute_script("return document.body.scrollHeight")
    for i in range(0, scroll_height, step):
        driver.execute_script(f"window.scrollTo(0, {i});")
        time.sleep(delay_sec)


def get_detailed_listing_info(driver, url):
    try:
        driver.execute_script("window.open('');")
        driver.switch_to.window(driver.window_handles[-1])
        print(f"  Navigating to {url}")
        driver.get(url)
        delay(2)
        slow_scroll(driver)
        delay(2)
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        driver.close()
        driver.switch_to.window(driver.window_handles[0])

        def get_text(selector, parent=soup):
            el = parent.select_one(selector)
            return clean_text(el.get_text()) if el else ''

        def get_text_array(selector, parent=soup):
            return [clean_text(el.get_text()) for el in parent.select(selector) if clean_text(el.get_text())]

        property_info = {
            'name': get_text('.propertyName, .communityName, .propertyTitle'),
            'address': get_text('.propertyAddress, .propertyAddressContainer'),
            'phone': get_text('.phoneNumber, .contactPhone'),
            'description': get_text('.descriptionSection, .propertyDescription'),
        }

        floor_plans = []
        for plan in soup.select('.pricingGridItem, .hasUnitGrid, .unitContainer, .unitGrid, .rentGridItem, .rentalGridItem'):
            name = get_text('.priceBedRangeLabel, .modelName, .unitLabel, .modelLabel, .bedRangeLabel, .unitNumber, h3', plan)
            price = get_text('.rentLabel, .pricing, .price, .rentDisplay, .rent', plan)
            details = get_text('.detailsLabel, .specs, .details', plan)

            beds = re.search(r'(\d+)\s*bed', details, re.I)
            baths = re.search(r'(\d+(?:\.\d+)?)\s*bath', details, re.I)
            sqft = re.search(r'(\d+(?:\s*[–-]\s*\d+)?)\s*sq\s*ft', details, re.I)

            features = get_text_array('.amenityItem, .feature, .unitFeature, .featureList li, .features li, .amenityList li, .unitDetails li', plan)

            if name and price:
                floor_plans.append({
                    'name': name,
                    'price': price,
                    'beds': beds.group(1) if beds else '',
                    'baths': baths.group(1) if baths else '',
                    'sqft': sqft.group(1) if sqft else '',
                    'availability': get_text('.availabilityInfo, .available, .availabilityDisplay, .availabilityItem', plan),
                    'features': features
                })

        amenities = {}
        for category in soup.select('.amenitiesSection h3, .amenityContainer h3, .amenitiesGroup h3'):
            category_name = clean_text(category.get_text())
            next_sibling = category.find_next_sibling()
            if next_sibling:
                items = get_text_array('li', next_sibling)
                if items:
                    amenities[category_name] = items

        if not amenities:
            all_items = get_text_array('.amenitiesSection li, .amenityContainer li, .amenitiesGroup li')
            if all_items:
                amenities['All Amenities'] = all_items

        return {
            'propertyInfo': property_info,
            'floorPlans': floor_plans,
            'amenities': amenities
        }

    except Exception as e:
        print(f"  Error getting detailed info: {str(e)}")
        try:
            driver.close()
            driver.switch_to.window(driver.window_handles[0])
        except:
            pass
        return None


def scrape_apartments_dot_com():
    options = Options()
    # options.add_argument('--headless')  # Enable for headless mode
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_argument('--disable-gpu')
    options.add_argument('--window-size=1440,900')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')

    driver = webdriver.Chrome(options=options)
    driver.set_page_load_timeout(30)

    all_listings = []
    successful_scrapes = 0
    failed_scrapes = 0

    try:
        print('Starting to scrape apartments.com...')
        search_url = 'https://www.apartments.com/san-diego-ca-92122/'
        driver.get(search_url)
        slow_scroll(driver)
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        listings = []

        for prop in soup.select('.property-info'):
            name_el = prop.select_one('.property-link')
            name = clean_text(name_el.get_text()) if name_el else ''
            url = name_el['href'] if name_el and name_el.has_attr('href') else ''
            if name and url:
                listings.append({'name': name, 'url': url})

        print(f'Found {len(listings)} total listings')

        for i, listing in enumerate(listings):
            print(f'\nProcessing listing {i + 1}/{len(listings)}: {listing["name"]}')
            detailed_info = get_detailed_listing_info(driver, listing["url"])

            if detailed_info:
                listing['details'] = detailed_info
                successful_scrapes += 1
                all_listings.append(listing)

                # Write to file after each success
                with open('apartments_listings_detailed.json', 'w') as f:
                    json.dump(all_listings, f, indent=2)

                print('  Floor Plans found:', len(detailed_info['floorPlans']))
                if detailed_info['amenities']:
                    print('  Amenity categories:', len(detailed_info['amenities']))
            else:
                failed_scrapes += 1
                print('  Failed to get details for this listing')

            if i < len(listings) - 1:
                wait_time = 1 + random.random()
                print(f'  Waiting {round(wait_time, 2)} seconds before next listing...')
                delay(wait_time)

        print('\nScraping completed!')
        print(f'Successfully scraped: {successful_scrapes} listings')
        print(f'Failed to scrape: {failed_scrapes} listings')

    finally:
        driver.quit()


if __name__ == "__main__":
    scrape_apartments_dot_com()
