# E-Commerce Orders Data Pipeline Report

## Pipeline Overview

| Metric                       | Value     |
|:-----------------------------|:----------|
| Raw rows                     | 49        |
| Clean analysis-ready rows    | 39        |
| Rows with quality issues     | 13        |
| Exact duplicate rows removed | 1         |
| Unique customers             | 39        |
| Unique products              | 18        |
| Net revenue                  | $3,665.40 |
| Total order value            | $4,052.23 |
| Average order value          | $115.78   |

## Data Quality Issues

| Issue                       |   Rows affected |
|:----------------------------|----------------:|
| invalid_quantity            |               3 |
| invalid_unit_price          |               2 |
| invalid_discount            |               2 |
| duplicate_row               |               2 |
| ship_date_before_order_date |               1 |
| missing_ship_date           |               1 |
| invalid_order_date          |               1 |
| invalid_email               |               1 |
| missing_email               |               1 |
| missing_order_date          |               1 |

## Revenue by Region

| region   |   orders |   net_revenue |   total_order_value |
|:---------|---------:|--------------:|--------------------:|
| Midwest  |       10 |       1553.31 |             1734.73 |
| West     |       10 |       1121.54 |             1223.51 |
| East     |        9 |        625.36 |              683.82 |
| South    |        6 |        365.19 |              410.17 |

## Revenue by Category

| category    |   orders |   units_sold |   net_revenue |
|:------------|---------:|-------------:|--------------:|
| Home Office |        6 |           12 |       1220.17 |
| Fitness     |        7 |           11 |        791.19 |
| Electronics |        8 |           12 |        687.92 |
| Kitchen     |        4 |            6 |        380.44 |
| Outdoor     |        5 |           11 |        377.88 |
| Stationery  |        5 |           49 |        207.8  |

## Top 5 Products by Net Revenue

| product_name   |   orders |   units_sold |   net_revenue |
|:---------------|---------:|-------------:|--------------:|
| Standing Desk  |        3 |            3 |        942.3  |
| Running Shoes  |        2 |            4 |        342    |
| Monitor        |        2 |            2 |        299.98 |
| Desk Lamp      |        3 |            9 |        277.87 |
| Trail Backpack |        3 |            3 |        233.88 |

## Orders by Status

| order_status   |   orders |
|:---------------|---------:|
| Delivered      |       19 |
| Shipped        |       13 |
| Pending        |        3 |
| Cancelled      |        2 |
| Refunded       |        1 |
| Returned       |        1 |
