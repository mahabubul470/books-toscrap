"""Sample HTML fixtures for crawler testing."""

BOOK_PAGE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>A Light in the Attic | Books to Scrape</title>
</head>
<body>
    <article class="product_page">
        <div class="product_main">
            <h1>A Light in the Attic</h1>
            <p class="price_color">£51.77</p>
            <p class="instock availability">
                <i class="icon-ok"></i>
                In stock (22 available)
            </p>
            <p class="star-rating Three"></p>
        </div>
        
        <div id="product_description">
            <p>It's hard to imagine a world without A Light in the Attic.</p>
        </div>
        
        <table class="table table-striped">
            <tr>
                <th>UPC</th><td>a897fe39b1053632</td>
            </tr>
            <tr>
                <th>Product Type</th><td>Books</td>
            </tr>
            <tr>
                <th>Price (excl. tax)</th><td>£51.77</td>
            </tr>
            <tr>
                <th>Price (incl. tax)</th><td>£51.77</td>
            </tr>
            <tr>
                <th>Tax</th><td>£0.00</td>
            </tr>
            <tr>
                <th>Availability</th><td>In stock (22 available)</td>
            </tr>
            <tr>
                <th>Number of reviews</th><td>0</td>
            </tr>
        </table>
    </article>
</body>
</html>
"""

CATEGORY_PAGE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Fiction | Books to Scrape</title>
</head>
<body>
    <section>
        <h1>Fiction</h1>
        <div>
            <ol class="row">
                <li class="col-xs-6 col-sm-4 col-md-3 col-lg-3">
                    <article class="product_pod">
                        <h3><a href="book1.html">Test Book 1</a></h3>
                        <p class="price_color">£10.99</p>
                        <p class="star-rating Four"></p>
                    </article>
                </li>
                <li class="col-xs-6 col-sm-4 col-md-3 col-lg-3">
                    <article class="product_pod">
                        <h3><a href="book2.html">Test Book 2</a></h3>
                        <p class="price_color">£15.99</p>
                        <p class="star-rating Five"></p>
                    </article>
                </li>
            </ol>
        </div>
        
        <div class="pager">
            <ul class="pager">
                <li class="next">
                    <a href="?page=2">next</a>
                </li>
            </ul>
        </div>
    </section>
</body>
</html>
"""

HOME_PAGE_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Books to Scrape</title>
</head>
<body>
    <div class="side_categories">
        <ul class="nav nav-list">
            <li><a href="/catalogue/category/books/fiction_10/index.html">Fiction</a></li>
            <li><a href="/catalogue/category/books/non-fiction_11/index.html">Non-Fiction</a></li>
            <li><a href="/catalogue/category/books/poetry_12/index.html">Poetry</a></li>
        </ul>
    </div>
    
    <section>
        <div>
            <ol class="row">
                <li class="col-xs-6 col-sm-4 col-md-3 col-lg-3">
                    <article class="product_pod">
                        <h3><a href="catalogue/book1.html">Book 1</a></h3>
                        <p class="price_color">£20.99</p>
                        <p class="star-rating Three"></p>
                    </article>
                </li>
            </ol>
        </div>
    </section>
</body>
</html>
"""


def get_book_page_html():
    """Get sample book page HTML."""
    return BOOK_PAGE_HTML


def get_category_page_html():
    """Get sample category page HTML."""
    return CATEGORY_PAGE_HTML


def get_home_page_html():
    """Get sample home page HTML."""
    return HOME_PAGE_HTML
