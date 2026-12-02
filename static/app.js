document.addEventListener("DOMContentLoaded", () => {
  const district = document.getElementById("district");
  const taluk = document.getElementById("taluk");
  if (!district || !taluk) return;

  const allLabel = taluk.dataset.all || "All taluks";

  async function loadTaluks(districtId, selectedId) {
    taluk.innerHTML = "";
    const first = document.createElement("option");
    first.value = "";
    first.textContent = allLabel;
    taluk.appendChild(first);
    if (!districtId) return;

    const res = await fetch(`/api/taluks/${districtId}`);
    const data = await res.json();
    data.forEach(t => {
      const opt = document.createElement("option");
      opt.value = t.id;
      opt.textContent = t.label;
      if (String(t.id) === String(selectedId)) opt.selected = true;
      taluk.appendChild(opt);
    });
  }

  district.addEventListener("change", () => loadTaluks(district.value, ""));
  loadTaluks(district.value, taluk.dataset.selected);
});