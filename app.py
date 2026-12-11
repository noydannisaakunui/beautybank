"""Entry point utama untuk menjalankan server web Beauty Bank."""

from __future__ import annotations

import os

from beautybank import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="127.0.0.1", port=port, debug=app.config.get("DEBUG", False))
