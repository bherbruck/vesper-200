const $ = selector => document.querySelector(selector)
const all = selector => [...document.querySelectorAll(selector)]
const film = $('#film')
const chapters = all('[data-time]')
const start = () => film.play().catch(() => {})
$('#watch').onclick = () => { film.currentTime = 0; start() }
for (const button of all('[data-file]')) {
  button.onclick = () => {
    if (button.getAttribute('aria-pressed') === 'true') return
    const t = film.currentTime, paused = film.paused
    for (const b of all('[data-file]')) b.setAttribute('aria-pressed', b === button)
    film.src = 'assets/' + button.dataset.file + '.mp4'
    film.currentTime = t
    chapters[1].lastChild.textContent = button.dataset.file === '4K' ? ' Stowed' : ' End view'
    if (!paused) start()
  }
}
for (const button of chapters) {
  button.onclick = () => { film.currentTime = +button.dataset.time; start() }
}
function update() {
  const current = chapters.filter(b => +b.dataset.time <= film.currentTime + .04).pop()
  chapters.forEach(b => b.setAttribute('aria-pressed', b === current))
}
film.ontimeupdate = update
for (const button of all('[data-view]')) {
  button.onclick = () => {
    for (const b of all('[data-view]')) b.setAttribute('aria-expanded', b === button)
    $('#drawing').src = 'assets/' + button.dataset.view + '.webp'
    $('#drawing').alt = 'CAD detail of ' + button.lastChild.textContent
    $('#drawingId').textContent = button.dataset.label
  }
}
function margin(key, delta) {
  $(key).textContent = (delta >= 0 ? '+' : '−') + Math.abs(delta).toFixed(2) + (delta >= 0 ? ' kW spare' : ' kW deficit')
  $(key).classList.toggle('low', delta < 0)
}
function estimate() {
  const wings = +$('#wings').value, temp = +$('#temp').value, flux = +$('#flux').value
  const power = 805.9392 * 1.361 * .30 * .94 * .91 * .89 * .97 * .996 * wings / 4
  const heat = 532.48 * (.9 * .84 * 5.670374419e-8 * temp ** 4 - flux) / 1000
  const load = Math.max(0, Math.min(power, heat * .97, 218) - 18)
  $('#nw').value = wings + ' of 4'
  $('#nt').value = temp + ' K'
  $('#nf').value = flux + ' W/m²'
  $('#power').textContent = power.toFixed(2)
  $('#heat').textContent = heat.toFixed(2)
  margin('#powerMargin', power - 218)
  margin('#heatMargin', heat - 218 / .97)
  $('#load').textContent = load.toFixed(1)
  $('#reason').textContent = load === 200 ? 'Target met under these assumptions' : (heat * .97 < power ? 'Limited by heat rejection' : 'Limited by generation')
  $('#reason').classList.toggle('low', load < 200)
}
for (const input of all('input')) input.oninput = estimate
$('#reset').onclick = () => { for (const i of all('input')) i.value = i.defaultValue; estimate() }
estimate()

const launch = $('#launchFilm')
const scenes = all('[data-scene]')
function playScene(time) {
  film.pause()
  launch.currentTime = time
  launch.play().catch(() => {})
}
$('#premiere').onclick = event => {
  event.preventDefault()
  history.replaceState(null, '', '#launch')
  launch.scrollIntoView({block:'center', behavior:'instant'})
  playScene(0)
}
scenes.forEach(button => button.onclick = () => playScene(+button.dataset.scene))
launch.ontimeupdate = () => {
  const current = scenes.filter(b => +b.dataset.scene <= launch.currentTime + .02).pop()
  scenes.forEach(b => b.setAttribute('aria-pressed', b === current))
}
launch.onplay = () => film.pause()
film.onplay = () => launch.pause()
