const http = require("http");
const fs = require("fs");
const path = require("path");
const WebSocket = require("ws");

const PORT = 3000;
const RADAR_URL = "ws://localhost:21700";

// HTTP-сервер для веб-приложения
const server = http.createServer((req, res) => {
    let filePath;

    if (req.url === "/") {
        filePath = path.join(__dirname, "index.html");
    } else {
        res.writeHead(404);
        res.end("Not found");
        return;
    }

    fs.readFile(filePath, (err, data) => {
        if (err) {
            res.writeHead(500);
            res.end("Server error");
            return;
        }

        res.writeHead(200, {
            "Content-Type": "text/html; charset=utf-8"
        });

        res.end(data);
    });
});

// WebSocket-сервер для браузеров
const wss = new WebSocket.Server({ server });

// Подключение к эмулятору радара
const radar = new WebSocket(RADAR_URL);

radar.on("open", () => {
    console.log("Подключение к радару установлено");
});

radar.on("message", (data) => {
    const message = data.toString();

    console.log("Получены данные от радара:", message);

    // Передаём данные всем подключенным браузерам
    wss.clients.forEach((client) => {
        if (client.readyState === WebSocket.OPEN) {
            client.send(message);
        }
    });
});

radar.on("close", () => {
    console.log("Соединение с радаром закрыто");
});

radar.on("error", (error) => {
    console.error("Ошибка WebSocket радара:", error.message);
});

wss.on("connection", (client) => {
    console.log("Подключился браузер");

    client.on("close", () => {
        console.log("Браузер отключился");
    });
});

server.listen(PORT, () => {
    console.log(`Приложение запущено: http://localhost:${PORT}`);
});