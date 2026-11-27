const http = require("http");
const fs = require("fs");
const path = require("path");
const WebSocket = require("ws");

const PORT = 3000;
const GPS_URL = "ws://localhost:21701";

// HTTP-сервер для страницы
const server = http.createServer((req, res) => {
    if (req.url !== "/") {
        res.writeHead(404);
        res.end("Not found");
        return;
    }

    const filePath = path.join(__dirname, "index.html");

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

// WebSocket для браузера
const wss = new WebSocket.Server({ server });

// Подключение к GPS-эмулятору
const gps = new WebSocket(GPS_URL);

gps.on("open", () => {
    console.log("Подключение к GPS-эмулятору установлено");
});

gps.on("message", (data) => {
    const message = data.toString();

    console.log("Получены данные GPS:", message);

    // Передаём данные всем подключённым браузерам
    wss.clients.forEach((client) => {
        if (client.readyState === WebSocket.OPEN) {
            client.send(message);
        }
    });
});

gps.on("close", () => {
    console.log("Соединение с GPS-эмулятором закрыто");
});

gps.on("error", (error) => {
    console.error("Ошибка WebSocket GPS:", error.message);
});

wss.on("connection", (client) => {
    console.log("Подключился браузер");

    client.on("close", () => {
        console.log("Браузер отключился");
    });
});

server.listen(PORT, () => {
    console.log(`GPS-приложение запущено: http://localhost:${PORT}`);
});