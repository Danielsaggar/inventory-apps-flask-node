const express = require('express');
const path = require('path');
const mysql = require('mysql2/promise');
require('dotenv').config();

const app = express();

// --- Config ---
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));
app.use(express.urlencoded({ extended: true }));
app.use(express.static(path.join(__dirname, 'public')));

const DB_SSL = (process.env.DB_SSL || 'true').toLowerCase() === 'true';

// Para validar CA en producción, pasa ssl: { ca: '...' }.
// Aquí, si DB_SSL=true, no rechazamos sin CA (demo).
const pool = mysql.createPool({
  host: process.env.DB_HOST,
  port: Number(process.env.DB_PORT || 3306),
  user: process.env.DB_USER,
  password: process.env.DB_PASSWORD,
  database: process.env.DB_NAME,
  ssl: DB_SSL ? { rejectUnauthorized: false } : undefined,
  waitForConnections: true,
  connectionLimit: 10,
  queueLimit: 0
});

async function initDb() {
  const sql = `
    CREATE TABLE IF NOT EXISTS items (
      id INT AUTO_INCREMENT PRIMARY KEY,
      name VARCHAR(255) NOT NULL,
      quantity INT NOT NULL DEFAULT 0,
      created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
      updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
        ON UPDATE CURRENT_TIMESTAMP
    )
  `;
  const conn = await pool.getConnection();
  try {
    await conn.query(sql);
  } finally {
    conn.release();
  }
}

// Rutas
app.get('/', async (req, res) => {
  const [rows] = await pool.query('SELECT id, name, quantity FROM items ORDER BY id');
  res.render('index', { items: rows });
});

app.get('/add', (req, res) => res.render('add_item'));

app.post('/add', async (req, res) => {
  const { name, quantity } = req.body;
  await pool.query('INSERT INTO items (name, quantity) VALUES (?, ?)', [name, Number(quantity)]);
  res.redirect('/');
});

app.get('/edit/:id', async (req, res) => {
  const id = Number(req.params.id);
  const [rows] = await pool.query('SELECT id, name, quantity FROM items WHERE id=?', [id]);
  const item = rows[0];
  if (!item) return res.status(404).send('Item no encontrado');
  res.render('edit_item', { item });
});

app.post('/edit/:id', async (req, res) => {
  const id = Number(req.params.id);
  const { name, quantity } = req.body;
  await pool.query('UPDATE items SET name=?, quantity=? WHERE id=?', [name, Number(quantity), id]);
  res.redirect('/');
});

app.get('/delete/:id', async (req, res) => {
  const id = Number(req.params.id);
  await pool.query('DELETE FROM items WHERE id=?', [id]);
  res.redirect('/');
});

const PORT = process.env.PORT || 3000;
initDb().then(() => {
  app.listen(PORT, () => console.log(`✅ Node Inventory (MySQL) en http://localhost:${PORT}`));
}).catch(err => {
  console.error('❌ Error iniciando DB:', err);
  process.exit(1);
});
