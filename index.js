console.log("Iniciando servidor...");

const express = require("express");
const cors = require("cors");

const app = express();
app.use(cors());
app.use(express.json());

// Ruta principal
app.get("/", (req, res) => {
  res.send("Servidor STT-TTS funcionando 🚀");
});

// Endpoint TTS
app.post("/speak", (req, res) => {
  const { text } = req.body;
  console.log("Texto recibido:", text);

  res.json({
    message: "Texto recibido correctamente",
    text: text
  });
});

// Puerto
const PORT = 3000;

app.listen(PORT, () => {
  console.log(`Servidor corriendo en http://localhost:${PORT}`);
});