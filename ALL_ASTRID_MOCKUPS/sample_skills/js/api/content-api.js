/* === DATA LAYER === */
let _data = null;

async function loadContent() {
  const resp = await fetch('data/content.json');
  _data = await resp.json();
  return _data;
}

function getData() { return _data; }

export { loadContent, getData };
