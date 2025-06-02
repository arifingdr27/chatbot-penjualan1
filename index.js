const express = require('express');
const dotenv = require('dotenv');
const supabase = require('./supabase');
const OpenAI = require('openai');

dotenv.config();
const app = express();
const port = 3000;

const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
});

app.use(express.json());

app.get('/', (req, res) => {
  res.send('Hello dari chatbot analitik!');
});

app.get('/ask', async (req, res) => {
  const question = req.query.question;
  if (!question) return res.status(400).json({ error: 'Pertanyaan tidak boleh kosong.' });

  try {
    // Query ke view agregasi
    const { data, error } = await supabase.get('/vw_salesman_summary');

    if (error) throw error;

    // Format data ringkas
    const summaryDataStr = data.map(d => `${d.nama_salesman}: ${d.total_value_so}`).join('\n');

    const prompt = `
Berikut adalah ringkasan data penjualan per salesman (top 10):

${summaryDataStr}

Jawablah pertanyaan berikut dengan ringkas dan akurat berdasarkan data di atas:

"${question}"
`;

    const response = await openai.chat.completions.create({
      model: 'gpt-4',
      messages: [
        { role: 'system', content: 'Kamu adalah asisten analitik penjualan yang membantu menjawab pertanyaan user berdasarkan data ringkas.' },
        { role: 'user', content: prompt }
      ],
      temperature: 0.2,
      max_tokens: 1000,
    });

    const jawaban = response.choices[0].message.content;
    res.json({ jawaban });

  } catch (err) {
    console.error('❌ ERROR DETAIL:', err.response?.data || err.message || err);
    res.status(500).json({ error: 'Terjadi kesalahan saat memproses pertanyaan.' });
  }
});

app.listen(port, () => {
  console.log(`✅ API jalan di http://localhost:${port}`);
});
