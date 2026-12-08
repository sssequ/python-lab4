import json

import httpx


REVIEWS_URL = "https://api.steampowered.com/IUserReviewsService/GetAppReviews/v1/"


# запрашивает сводку отзывов, если у игры есть страница в steam
async def get_reviews(app_id):
    if app_id is None:
        return None

    filters = {
        "appid": app_id,
        "filter": 1,  # сначала свежие отзывы
        "purchase_type": 1,  # отзывы со всех типов покупки
        "num_per_page": 1,  # сводка приходит уже со страницы из одного отзыва
    }
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(REVIEWS_URL, params={"input_json": json.dumps(filters)})
            response.raise_for_status()

        summary = response.json()["response"]["query_summary"]
        positive = summary["total_positive"]
        total = summary["total_reviews"]
    except (httpx.HTTPError, KeyError, TypeError, ValueError):
        return None

    if type(total) is not int or total <= 0:
        return None
    if type(positive) is not int or not 0 <= positive <= total:
        return None

    return positive, total
