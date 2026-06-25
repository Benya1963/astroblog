import os

SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key")
DATABASE_URL = os.environ.get("DATABASE_URL")

SMTP_CONFIG = {
    "user": os.environ.get("SMTP_USER"),
    "pass": os.environ.get("SMTP_PASS"),
    "server": os.environ.get("SMTP_SERVER", "smtp.yandex.ru"),
    "port": int(os.environ.get("SMTP_PORT", 465))
}

DADATA_TOKEN = "5e4b937eb52e0eb7a1b4752fefef8a1b110bbf9d"

PRIVACY_TEXT = "Мы собираем данные только для расчета прогноза. Информация не передается третьим лицам и хранится в зашифрованном виде."

LABELS = {
    "sun": "Солнце",
    "moon": "Луна",
    "health": "Здоровье",
    "finance": "Финансы",
    "disclaimer": "Материал носит информационно-развлекательный характер. Не является медицинской или финансовой консультацией."
}

NAVBAR = """
<nav class="navbar navbar-expand-lg navbar-dark bg-primary mb-4 shadow sticky-top">
  <div class="container">
    <a class="navbar-brand fw-bold" href="/">★ ЗвездыПро</a>
    <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#mainNav">
      <span class="navbar-toggler-icon"></span>
    </button>
    <div class="collapse navbar-collapse" id="mainNav">
      <ul class="navbar-nav ms-auto">
        <li class="nav-item"><a class="nav-link" href="/">Блог</a></li>
        <li class="nav-item"><a class="nav-link" href="/express">Экспресс</a></li>
        <li class="nav-item"><a class="nav-link" href="/full">Полный прогноз</a></li>
        <li class="nav-item"><a class="nav-link" href="/search">Поиск</a></li>
        <li class="nav-item"><a class="nav-link" href="/about">О нас</a></li>
      </ul>
    </div>
  </div>
</nav>
"""

DADATA_SCRIPT = """
<style>
.dadata-dropdown {
  position: absolute; z-index: 9999; background: white; border: 1px solid #ced4da;
  border-top: none; border-radius: 0 0 0.25rem 0.25rem; max-height: 250px;
  overflow-y: auto; width: 100%; box-shadow: 0 4px 6px rgba(0,0,0,0.1);
  margin: 0; padding: 0; list-style: none;
}
.dadata-item { padding: 0.5rem 1rem; cursor: pointer; font-size: 0.95rem; }
.dadata-item:hover { background-color: #f8f9fa; }
</style>
<script>
const DADATA_TOKEN = '5e4b937eb52e0eb7a1b4752fefef8a1b110bbf9d';
function initDadata() {
  var inputs = document.querySelectorAll('input[name="city"]');
  inputs.forEach(function(input) {
    input.parentElement.style.position = 'relative';
    var dropdown = document.createElement('div');
    dropdown.className = 'dadata-dropdown';
    dropdown.style.display = 'none';
    input.parentElement.appendChild(dropdown);
    var timer;
    input.addEventListener('input', function() {
      clearTimeout(timer);
      var query = input.value.trim();
      if (query.length < 2) { dropdown.style.display = 'none'; return; }
      timer = setTimeout(function() {
        fetch('https://suggestions.dadata.ru/suggestions/api/4_1/rs/suggest/address', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json', 'Accept': 'application/json', 'Authorization': 'Token ' + DADATA_TOKEN },
          body: JSON.stringify({ query: query, bounds: 'city-settlement', count: 5 })
        })
        .then(function(res) { if (!res.ok) return null; return res.json(); })
        .then(function(data) {
          dropdown.innerHTML = '';
          if (data && data.suggestions && data.suggestions.length > 0) {
            data.suggestions.forEach(function(s) {
              var item = document.createElement('div');
              item.className = 'dadata-item';
              item.textContent = s.value;
              item.addEventListener('click', function() { input.value = s.value; dropdown.style.display = 'none'; });
              dropdown.appendChild(item);
            });
            dropdown.style.display = 'block';
          } else { dropdown.style.display = 'none'; }
        })
        .catch(function(err) { console.error('[DaData] Error:', err); });
      }, 300);
    });
    document.addEventListener('click', function(e) {
      if (!input.parentElement.contains(e.target)) dropdown.style.display = 'none';
    });
  });
}
if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', initDadata); } 
else { setTimeout(initDadata, 100); }
</script>
"""