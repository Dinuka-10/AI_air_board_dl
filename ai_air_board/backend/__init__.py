import mimetypes

# Windows can map .css/.js to the wrong MIME type through the registry.
# This runs before backend.main creates StaticFiles.
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("text/javascript", ".js")