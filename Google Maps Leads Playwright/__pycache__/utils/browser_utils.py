def block_resources(page):
    def route_handler(route, request):
        if request.resource_type in ["image", "media", "font"]:
            route.abort()
        else:
            route.continue_()

    page.route("**/*", route_handler)
