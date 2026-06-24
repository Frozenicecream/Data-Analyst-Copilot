def generate_sql(question):

    q = question.lower()

    if "region" in q:

        return """
        SELECT region,
               SUM(revenue) AS total_revenue
        FROM orders
        GROUP BY region
        ORDER BY total_revenue DESC
        """

    elif "category" in q:

        return """
        SELECT category,
               SUM(revenue) AS total_revenue
        FROM orders
        GROUP BY category
        ORDER BY total_revenue DESC
        """

    elif "trend" in q:

        return """
        SELECT order_date,
               SUM(revenue) AS total_revenue
        FROM orders
        GROUP BY order_date
        ORDER BY order_date
        """

    elif "top products" in q:

        return """
        SELECT product,
               SUM(revenue) AS total_revenue
        FROM orders
        GROUP BY product
        ORDER BY total_revenue DESC
        LIMIT 10
        """

    return None
