/* Helper peta Leaflet + OpenStreetMap untuk halaman Lokasi & Admin Lokasi (FR-05 & FR-20). */

function escapeHtml(value) {
  return String(value || "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

window.BeautyBankMaps = {
  initPublicMap: function (elementId, locations) {
    const el = document.getElementById(elementId);
    if (!el || typeof L === "undefined") return;

    const validCoords = locations.filter((loc) => loc.lat !== null && loc.lng !== null);
    const center = validCoords.length ? [validCoords[0].lat, validCoords[0].lng] : [-6.3646, 106.8286];

    const map = L.map(elementId).setView(center, 14);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 19,
    }).addTo(map);

    const markersById = {};
    validCoords.forEach(function (loc) {
      const marker = L.marker([loc.lat, loc.lng]).addTo(map);
      marker.bindPopup(
        "<strong>" +
          escapeHtml(loc.nama) +
          "</strong><br>" +
          escapeHtml(loc.alamat) +
          "<br><small>Material: " +
          escapeHtml((loc.material_diterima || []).join(", ")) +
          "</small>"
      );
      markersById[loc.id] = marker;
    });

    document.querySelectorAll("[data-focus-location]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        const id = Number(btn.getAttribute("data-focus-location"));
        const marker = markersById[id];
        if (marker) {
          map.setView(marker.getLatLng(), 16);
          marker.openPopup();
        }
      });
    });
  },

  initAdminPickerMap: function (elementId, locations, latInputId, lngInputId, labelId) {
    const el = document.getElementById(elementId);
    if (!el || typeof L === "undefined") return;

    const map = L.map(elementId).setView([-6.3646, 106.8286], 14);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap contributors",
      maxZoom: 19,
    }).addTo(map);

    locations
      .filter((loc) => loc.lat !== null && loc.lng !== null)
      .forEach(function (loc) {
        const color = loc.status === "Aktif" ? "#65A26F" : "#7A6A6E";
        L.circleMarker([loc.lat, loc.lng], {
          radius: 8,
          fillColor: color,
          color: "#FFFFFF",
          weight: 2,
          fillOpacity: 0.95,
        })
          .addTo(map)
          .bindPopup("<strong>" + escapeHtml(loc.nama) + "</strong> (" + escapeHtml(loc.status) + ")");
      });

    let newPin = null;
    const latInput = document.getElementById(latInputId);
    const lngInput = document.getElementById(lngInputId);
    const labelEl = document.getElementById(labelId);

    map.on("click", function (e) {
      const lat = e.latlng.lat.toFixed(6);
      const lng = e.latlng.lng.toFixed(6);
      if (latInput) latInput.value = lat;
      if (lngInput) lngInput.value = lng;
      if (labelEl) labelEl.textContent = "Koordinat terpilih: " + lat + ", " + lng;

      if (newPin) {
        newPin.setLatLng(e.latlng);
      } else {
        newPin = L.circleMarker(e.latlng, {
          radius: 9,
          fillColor: "#FF7D99",
          color: "#111111",
          weight: 2,
          fillOpacity: 1,
        }).addTo(map);
      }
    });
  },
};
