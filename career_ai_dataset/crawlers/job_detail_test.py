import asyncio
import json
import os
import random
from playwright.async_api import async_playwright
from playwright_stealth import Stealth 

BASE_PATH = "dataraw/jobs/"
os.makedirs(BASE_PATH, exist_ok=True)

def get_next_job_id():
    existing_files = [f for f in os.listdir(BASE_PATH) if f.startswith("job_") and f.endswith(".json")]
    if not existing_files: return 0
    ids = [int(f.split('_')[1].split('.')[0]) for f in existing_files if f.split('_')[1].split('.')[0].isdigit()]
    return max(ids) + 1 if ids else 0

async def crawl_careerlink_v3():
    async with Stealth().use_async(async_playwright()) as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        # Chặn ảnh/CSS để tiết kiệm RAM và băng thông
        await page.route("**/*", lambda route: route.abort() 
            if route.request.resource_type in ["image", "media", "font", "stylesheet"] 
            else route.continue_())

        job_id = get_next_job_id() 
        
        # Sửa page_num để chạy tiếp từ trang 24
        for page_num in range(24, 685): 
            target_url = f"https://www.careerlink.vn/vieclam/list?page={page_num}"
            print(f"\n>>> ĐANG XỬ LÝ TRANG {page_num}")
            
            retry_count = 0
            while retry_count < 3: # Cho phép thử lại tối đa 3 lần nếu lỗi 504
                try:
                    response = await page.goto(target_url, wait_until="domcontentloaded", timeout=90000)
                    
                    # Kiểm tra nếu server trả về lỗi 504 hoặc 403
                    if not response or response.status in [504, 403]:
                        print(f"⚠️ Lỗi {response.status if response else 'Timeout'}! Nghỉ 30s rồi thử lại lần {retry_count+1}...")
                        await page.wait_for_timeout(30000)
                        retry_count += 1
                        continue
                    
                    # Nếu load thành công nhưng trang trắng about:blank
                    if page.url == "about:blank":
                        await page.reload(wait_until="domcontentloaded")

                    await page.wait_for_timeout(random.randint(3000, 5000)) 
                    
                    links = await page.eval_on_selector_all("a", "els => els.map(el => el.href)")
                    page_job_links = list(set([l for l in links if "/tim-viec-lam/" in l and "keyword_use" not in l]))
                    
                    if len(page_job_links) == 0:
                        print("⚠️ Không thấy job nào. Có thể đang bị chặn. Đang thử load lại...")
                        await page.reload(wait_until="domcontentloaded")
                        await page.wait_for_timeout(5000)
                        continue

                    print(f"-> Bắt được {len(page_job_links)} jobs. Tiến hành cào...")
                    
                    for i, link in enumerate(page_job_links):
                        try:
                            await page.goto(link, wait_until="domcontentloaded", timeout=60000)
                            await page.wait_for_timeout(random.randint(1500, 2500))
                            
                            content = await page.locator("body").inner_text()
                            with open(f"{BASE_PATH}job_{job_id}.json", "w", encoding="utf-8") as f:
                                json.dump({"url": link, "content": content, "source": "CareerLink"}, f, ensure_ascii=False, indent=2)
                            
                            print(f"   ✅ job_{job_id}.json")
                            job_id += 1 
                        except: continue
                    
                    break # Thành công trang này thì thoát vòng lặp retry

                except Exception as e:
                    print(f"❌ Lỗi trang {page_num}: {e}")
                    await page.wait_for_timeout(10000)
                    retry_count += 1

        await browser.close()

if __name__ == "__main__":
    asyncio.run(crawl_careerlink_v3())