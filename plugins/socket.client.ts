import { io } from "socket.io-client";

const socket = io(
	window.location.hostname === "localhost"
		? import.meta.env.VITE_SOCKET_URL || "http://localhost:3003"
		: ""
);

export default defineNuxtPlugin(() => {
	return {
		provide: {
			io: socket,
		},
	};
});
