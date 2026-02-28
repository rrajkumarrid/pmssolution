# generate_pages.py
# Creates all booking + category pages with a standardized form & script,
# and patches nav links in index.html.

import os
from pathlib import Path

ADMIN_EMAIL = "professional.multi.service.solution@gmail.com"
ENDPOINT_PLACEHOLDER = "YOUR_APPS_SCRIPT_WEB_APP_URL"  # replace in pages when your endpoint is ready

root = Path(".")
html_dir = root / "HTML"
html_dir.mkdir(exist_ok=True)

booking_form_and_script = f"""
<form id="bookingForm" class="row g-3" method="post">
  <input type="hidden" name="service" id="service" value="">
  <input type="hidden" name="source_url" id="source_url" value="">
  <div class="col-md-6">
    <label class="form-label">Full Name</label>
    <input type="text" class="form-control" name="name" required>
  </div>
  <div class="col-md-6">
    <label class="form-label">Phone</label>
    <input type="tel" class="form-control" name="phone" required>
  </div>
  <div class="col-md-6">
    <label class="form-label">Email</label>
    <input type="email" class="form-control" name="email">
  </div>
  <div class="col-md-6">
    <label class="form-label">City</label>
    <input type="text" class="form-control" name="city">
  </div>
  <div class="col-12">
    <label class="form-label">Address</label>
    <input type="text" class="form-control" name="address" required>
  </div>
  <div class="col-md-6">
    <label class="form-label">Preferred Date</label>
    <input type="date" class="form-control" name="date">
  </div>
  <div class="col-md-6">
    <label class="form-label">Preferred Time</label>
    <input type="time" class="form-control" name="time">
  </div>
  <div class="col-12">
    <label class="form-label">Additional Details</label>
    <textarea class="form-control" name="details" rows="4"></textarea>
  </div>
  <div class="col-12">
    <button type="submit" class="btn btn-brand">Confirm Booking</button>
    <a href="../index.html" class="btn btn-outline-light ms-2">Back to Home</a>
  </div>
</form>
<div id="successMsg" style="display:none; margin-top:12px" class="alert alert-success">✔ Booking submitted successfully! We'll contact you shortly.</div>
<div id="errorMsg" style="display:none; margin-top:12px" class="alert alert-danger">⚠ Could not submit right now. Please try again or call us.</div>
<script>
  // >>>> Replace ENDPOINT once your Apps Script Web App is deployed
  const ENDPOINT = '{ENDPOINT_PLACEHOLDER}';
  const ADMIN_EMAIL = '{ADMIN_EMAIL}';

  const form = document.getElementById('bookingForm');
  const successMsg = document.getElementById('successMsg');
  const errorMsg = document.getElementById('errorMsg');
  const svc = document.getElementById('service');
  const src = document.getElementById('source_url');

  // Prefill hidden fields
  svc.value = document.querySelector('.section-title')?.textContent?.trim() || document.title;
  src.value = location.href;

  form.addEventListener('submit', async (e) => {{
    e.preventDefault();
    successMsg.style.display = 'none';
    errorMsg.style.display = 'none';

    const data = Object.fromEntries(new FormData(form).entries());
    data.timestamp = new Date().toISOString();

    try {{
      if (ENDPOINT.startsWith('http')) {{
        const res = await fetch(ENDPOINT, {{
          method: 'POST',
          headers: {{ 'Content-Type': 'application/json' }},
          body: JSON.stringify(data)
        }});
        const out = await res.json();
        if (!res.ok || out.ok === false) throw new Error('Server error');
        successMsg.style.display = 'block';
        form.reset();
        svc.value = document.querySelector('.section-title')?.textContent?.trim() || document.title;
        src.value = location.href;
      }} else {{
        const subject = encodeURIComponent('New Booking Request');
        const body = encodeURIComponent(Object.entries(data).map(([k,v]) => `${{k}}: ${{v}}`).join('\\n'));
        window.location.href = `mailto:${{ADMIN_EMAIL}}?subject=${{subject}}&body=${{body}}`;
        successMsg.style.display = 'block';
      }}
    }} catch (err) {{
      console.error(err);
      errorMsg.style.display = 'block';
    }}
  }});
</script>
"""

def wrap_page(title, subtitle, breadcrumb, points=None):
    pts = "".join([f"<li>• {p}</li>" for p in (points or [])])
    points_block = f'<ul class="section-sub">{pts}</ul>' if pts else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title} – PMSS</title>
  <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600;700&display=swap" rel="stylesheet" />
  <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet" crossorigin="anonymous" />
  <link rel="stylesheet" href="../stylesheet.css" type="text/css" />
</head>
<body>
  <nav class="navbar navbar-expand-lg py-2 border-bottom fixed-top">
    <div class="container container-narrow">
      <a class="navbar-brand fw-semibold" href="../index.html">Professional Multi-Service Solution</a>
      <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarSupportedContent">
        <span class="navbar-toggler-icon"></span>
      </button>
    </div>
  </nav>
  <div style="height:70px"></div>

  <header class="section pt-4 pb-0">
    <div class="container container-narrow">
      <nav aria-label="breadcrumb">
        <ol class="breadcrumb">
          <li class="breadcrumb-item"><a href="../index.html">Home</a></li>
          <li class="breadcrumb-item active" aria-current="page">{breadcrumb}</li>
        </ol>
      </nav>
      <h1 class="section-title">{title}</h1>
      <p class="section-sub">{subtitle}</p>
      {points_block}
    </div>
  </header>

  <section class="section">
    <div class="container container-narrow">
      <h2 class="section-title">Book This Service</h2>
      <p class="section-sub">Fill in your details and we'll confirm your booking shortly.</p>
      {booking_form_and_script}
    </div>
  </section>

  <footer>
    <p class="text-center pt-3 pb-4 m-0">Professional Multi-Service Solution © 2026 All rights reserved</p>
  </footer>

  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js" crossorigin="anonymous"></script>
</body>
</html>"""

# 20 SERVICE PAGES
pages = {
    # Construction
    "construction_new_building.html": {
        "title": "Construction – New Building",
        "breadcrumb": "Construction / New Building",
        "subtitle": "End‑to‑end construction for residential and commercial projects.",
        "points": ["Planning & permits", "Structural work", "Finishing & handover"]
    },
    "construction_materials.html": {
        "title": "Construction – Materials",
        "breadcrumb": "Construction / Materials",
        "subtitle": "Quality construction materials delivered on time at best rates.",
        "points": ["Cement, steel, aggregates", "Bulk orders", "Verified suppliers"]
    },
    "construction_labours.html": {
        "title": "Construction – Labours",
        "breadcrumb": "Construction / Labours",
        "subtitle": "Skilled and unskilled workforce for civil, electrical, and finishing.",
        "points": ["Masons, carpenters, electricians", "Daily/contract basis", "On‑site supervision"]
    },
    "construction_renovation.html": {
        "title": "Construction – Renovation",
        "breadcrumb": "Construction / Renovation",
        "subtitle": "Remodeling, retrofitting, and space upgrades with minimal downtime.",
        "points": ["Kitchen & bath", "Flooring & painting", "Structural repairs"]
    },
    # AC
    "ac_installation.html": {
        "title": "AC Service – Installation",
        "breadcrumb": "AC Service / Installation",
        "subtitle": "Split, window, cassette AC installations with proper vacuuming and testing.",
        "points": ["Site inspection", "Copper piping & insulation", "Gas pressure checks"]
    },
    "ac_gas_filling.html": {
        "title": "AC Service – Gas Filling",
        "breadcrumb": "AC Service / Gas Filling",
        "subtitle": "Leak testing and refrigerant refill with warranty on workmanship.",
        "points": ["R32/R410A handling", "Nitrogen testing", "Performance validation"]
    },
    "ac_repair.html": {
        "title": "AC Service – Repair",
        "breadcrumb": "AC Service / Repair",
        "subtitle": "Quick diagnosis and repair for cooling, noise, or power issues.",
        "points": ["PCB, compressor, fan issues", "Spare replacement", "Safety checks"]
    },
    "ac_cleaning.html": {
        "title": "AC Service – Cleaning",
        "breadcrumb": "AC Service / Cleaning",
        "subtitle": "Deep cleaning of filters, coils, and drain to restore cooling efficiency.",
        "points": ["Foam wash", "Drain flush", "Odour removal"]
    },
    # Cab
    "cab_local_trips.html": {
        "title": "Cab Service – Local Trips",
        "breadcrumb": "Cab Service / Local Trips",
        "subtitle": "Point‑to‑point, hourly rentals, and city errands with professional drivers.",
        "points": ["Hatchback/Sedan/SUV options", "Easy reschedule", "GPS‑enabled"]
    },
    "cab_airport_drop.html": {
        "title": "Cab Service – Airport Drop",
        "breadcrumb": "Cab Service / Airport Drop",
        "subtitle": "On‑time airport drop and pickup with live tracking and buffer planning.",
        "points": ["24×7 service", "Flight tracking", "Fixed transparent fares"]
    },
    "cab_outstation_travel.html": {
        "title": "Cab Service – Outstation Travel",
        "breadcrumb": "Cab Service / Outstation Travel",
        "subtitle": "Comfortable intercity rides with experienced long‑route drivers.",
        "points": ["One‑way & round trips", "Multi‑day packages", "Clean, well‑maintained cars"]
    },
    # Electrical
    "electrical_wiring.html": {
        "title": "Electrical Works – Wiring",
        "breadcrumb": "Electrical Works / Wiring",
        "subtitle": "Safe, standards‑compliant wiring for homes and commercial spaces.",
        "points": ["New wiring & rewiring", "MCB/DB work", "Earthing & surge protection"]
    },
    "electrical_repair.html": {
        "title": "Electrical Works – Repair",
        "breadcrumb": "Electrical Works / Repair",
        "subtitle": "Fault finding and fixes for switches, lights, sockets, and appliances.",
        "points": ["Shorts & overloads", "Fixture replacement", "Safety audit"]
    },
    # Sand
    "sand_m.html": {
        "title": "Sand Supply – M Sand",
        "breadcrumb": "Sand Supply / M Sand",
        "subtitle": "High‑quality manufactured sand suitable for concrete and masonry.",
        "points": ["Consistent grading", "Dust‑controlled", "Bulk delivery"]
    },
    "sand_normal.html": {
        "title": "Sand Supply – Normal Sand",
        "breadcrumb": "Sand Supply / Normal Sand",
        "subtitle": "River/riverbed sand for plastering and general civil works.",
        "points": ["Screened & cleaned", "On‑time delivery", "Flexible quantities"]
    },
}

# 5 CATEGORY PAGES
categories = {
    "construction.html": ("Construction Services", "All construction services in one place."),
    "ac_service.html": ("AC Services", "Book installation, repair, cleaning, or gas filling."),
    "cab_service.html": ("Cab Services", "Local, airport, and outstation cab bookings."),
    "electrical_works.html": ("Electrical Works", "Wiring, repair & electrical support."),
    "sand_supply.html": ("Sand Supply", "M sand and normal sand delivery services."),
}

def make_category_page(title, subtitle):
    return f"""<!DOCTYPE html>
<html><head>
<meta charset='UTF-8'><meta name='viewport' content='width=device-width, initial-scale=1.0'>
<title>{title}</title>
<link rel="stylesheet" href="../stylesheet.css">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
<nav class="navbar navbar-expand-lg py-2 border-bottom fixed-top">
  <div class="container container-narrow">
    <a class="navbar-brand fw-semibold" href="../index.html">Professional Multi-Service Solution</a>
  </div>
</nav>
<div style='height:70px'></div>
<section class='section'>
  <div class='container container-narrow'>
    <h1 class='section-title'>{title}</h1>
    <p class='section-sub'>{subtitle}</p>
  </div>
</section>
<section class='section'>
  <div class='container container-narrow'>
    <h2 class='section-title'>Book This Service</h2>
    <p class='section-sub'>Fill in your details and we'll confirm your booking shortly.</p>
    {booking_form_and_script}
  </div>
</section>
<footer><p class='text-center pt-3 pb-4 m-0'>Professional Multi-Service Solution © 2026</p></footer>
</body></html>"""

# Write service pages
for fname, meta in pages.items():
    (html_dir / fname).write_text(
        wrap_page(meta["title"], meta["subtitle"], meta["breadcrumb"], meta["points"]),
        encoding="utf-8"
    )

# Write category pages
for fname, (title, subtitle) in categories.items():
    (html_dir / fname).write_text(make_category_page(title, subtitle), encoding="utf-8")

# Patch index.html nav links
idx = Path("index.html")
if idx.exists():
    html = idx.read_text(encoding="utf-8")
    # Category titles
    html = html.replace('href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">construction',
                        'href="./HTML/construction.html" role="button" data-bs-toggle="dropdown" aria-expanded="false">construction')
    html = html.replace('href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">Ac Service',
                        'href="./HTML/ac_service.html" role="button" data-bs-toggle="dropdown" aria-expanded="false">Ac Service')
    html = html.replace('href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">Cab Service',
                        'href="./HTML/cab_service.html" role="button" data-bs-toggle="dropdown" aria-expanded="false">Cab Service')
    html = html.replace('href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">Electrical Works',
                        'href="./HTML/electrical_works.html" role="button" data-bs-toggle="dropdown" aria-expanded="false">Electrical Works')
    html = html.replace('href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">Sand Supply',
                        'href="./HTML/sand_supply.html" role="button" data-bs-toggle="dropdown" aria-expanded="false">Sand Supply')

    # Dropdown items
    html = html.replace('./HTML/Interior_Painting.html','./HTML/construction_new_building.html')
    html = html.replace('./HTML/Exterior_Painting.html','./HTML/construction_materials.html')
    html = html.replace('>Labors</a>', ' href="./HTML/construction_labours.html">Labors</a>')
    html = html.replace('>Renovation</a>', ' href="./HTML/construction_renovation.html">Renovation</a>')

    html = html.replace('./HTML/Deep_Cleaning.html','./HTML/ac_installation.html')
    html = html.replace('./HTML/Normal_Cleaning.html','./HTML/ac_gas_filling.html')
    html = html.replace('./HTML/Bathroom_Cleaning.html','./HTML/ac_repair.html')
    html = html.replace('>Cleaning</a>', ' href="./HTML/ac_cleaning.html">Cleaning</a>')

    html = html.replace('>Local Trips</a>', ' href="./HTML/cab_local_trips.html">Local Trips</a>')
    html = html.replace('>Airport Drop</a>', ' href="./HTML/cab_airport_drop.html">Airport Drop</a>')
    html = html.replace('>OutStation Travel</a>', ' href="./HTML/cab_outstation_travel.html">OutStation Travel</a>')

    html = html.replace('>Wiring</a>', ' href="./HTML/electrical_wiring.html">Wiring</a>')
    html = html.replace('>repair</a>', ' href="./HTML/electrical_repair.html">repair</a>')

    html = html.replace('>M Sand</a>', ' href="./HTML/sand_m.html">M Sand</a>')
    html = html.replace('>Normal Sand</a>', ' href="./HTML/sand_normal.html">Normal Sand</a>')

    # Footer quick links tweaks
    html = html.replace('>Ac Service</a>', ' href="./HTML/ac_installation.html">Ac Service</a>')
    html = html.replace('>Cab Service</a>', ' href="./HTML/cab_local_trips.html">Cab Service</a>')

    idx.write_text(html, encoding="utf-8")

print("✅ Generated service & category pages and patched index.html.")
print("➡ Now open HTML/*.html or run a local server to test.")