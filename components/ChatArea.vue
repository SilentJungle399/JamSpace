<template>
	<section class="chat-area">
		<div class="chat" id="chat" v-if="loggedIn">
			<div
				class="message"
				v-for="(msg, index) in msgs"
				:key="msg.timestamp + '-' + index"
				:class="{ system: msg.user.id === '0', continuation: isContinuation(index) }"
			>
				<template v-if="msg.user.id !== '0'"
					><img
						v-if="!isContinuation(index)"
						:src="`https://cdn.discordapp.com/avatars/${msg.user.id}/${msg.user.avatar}`"
						alt=""
					/><span v-else class="avatar-spacer"></span>
					<div class="message-content">
						<div class="message-details" v-if="!isContinuation(index)">
							<span class="author-name">{{ msg.user.global_name }}</span
							><span class="message-time">{{ formatDate(msg.timestamp) }}</span>
						</div>
						<div class="message-text">{{ msg.content }}</div>
					</div></template
				>
				<template v-else
					><span class="system-icon material-symbols-outlined">{{
						systemIcon(msg.content)
					}}</span
					><span class="system-text">{{ msg.content }}</span
					><span class="system-time">{{ formatDate(msg.timestamp) }}</span></template
				>
			</div>
		</div>
		<div v-else class="login-box">
			<div class="login-card">
				<span class="login-icon material-symbols-outlined">forum</span>
				<h2>Join the conversation</h2>
				<p>Sign in with Discord to chat with everyone listening.</p>
				<button class="login" @click="login">
					<span class="material-symbols-outlined">login</span> Login via Discord
				</button>
			</div>
		</div>
		<form
			class="composer"
			v-if="loggedIn && user?.permission !== 2"
			@submit.prevent="sendMessage"
		>
			<input
				type="text"
				placeholder="Write a message…"
				v-model="msgInput"
				maxlength="199"
			/><button aria-label="Send message" type="submit">
				<span class="material-symbols-outlined">arrow_upward</span>
			</button>
		</form>
	</section>
</template>
<script setup lang="ts">
import { useAuth, useChat } from "~/store";
import moment from "moment";
const { $io } = useNuxtApp();
const auth = useAuth();
const chat = useChat();
const loggedIn = computed(() => !!auth.token);
const user = computed(() => auth.user);
const msgs = computed(() => chat.messages);
const msgInput = ref("");
const formatDate = (timestamp: number) => moment(timestamp).calendar();
const isContinuation = (index: number) => {
	const current = msgs.value[index];
	const previous = msgs.value[index - 1];
	return (
		!!previous &&
		current.user.id !== "0" &&
		previous.user.id === current.user.id &&
		current.timestamp - previous.timestamp < 5 * 60 * 1000
	);
};
const systemIcon = (content: string) =>
	/added/i.test(content)
		? "queue_music"
		: /paused/i.test(content)
		? "pause"
		: /resumed|playing/i.test(content)
		? "play_arrow"
		: /seek/i.test(content)
		? "fast_forward"
		: "info";
onMounted(() => {
	const elem = document.getElementById("chat");
	if (elem) elem.scrollTop = elem.scrollHeight;
	setTimeout(() => {
		const node = document.getElementById("chat");
		if (node && node.scrollHeight === 0) node.scrollTop = node.scrollHeight;
	}, 2000);
	const isHere = ref(true);
	window.addEventListener("blur", () => (isHere.value = false));
	window.addEventListener("focus", () => (isHere.value = true));
	$io.on("newIncomingMessage", async (message: any) => {
		if (
			![undefined, "", "0", 0, user.value?.id].includes(message?.user?.id) &&
			message.content &&
			!isHere.value &&
			"Notification" in window
		) {
			if (Notification.permission === "default") await Notification.requestPermission();
			if (Notification.permission === "granted") {
				const notification = new Notification(`${message.user.username} - JamSpace`, {
					body: message.content,
					icon: `https://cdn.discordapp.com/avatars/${message.user?.id}/${message.user?.avatar}`,
				});
				notification.onclick = function () {
					window.focus();
					this.close();
				};
			}
		}
		const node = document.getElementById("chat");
		if (node && node.scrollHeight - (node.scrollTop + node.clientHeight) < 400)
			setTimeout(() => {
				node.scrollTop = node.scrollHeight;
			}, 100);
	});
});
const sendMessage = () => {
	if (msgInput.value.trim().length > 0 && msgInput.value.trim().length < 200) {
		chat.sendMessage({ content: msgInput.value });
		msgInput.value = "";
	}
};
const login = async () => {
	const baseUrl = window.location.origin;
	const url = `https://discord.com/api/oauth2/authorize?client_id=900755240532471888&redirect_uri=${encodeURIComponent(
		`${baseUrl}/api/callback`
	)}&response_type=code&scope=identify`;
	const popup = window.open(
		url,
		"Discord Auth",
		"scrollbars=no,resizable=no,status=no,location=no,toolbar=no,menubar=no,width=700,height=800,left=50%,top=50%"
	);
	const interval = setInterval(() => popup?.postMessage("", baseUrl), 500);
	window.addEventListener(
		"message",
		(event) => {
			if (event.data.code) {
				clearInterval(interval);
				popup?.close();
				$io.emit(
					"validateLogin",
					event.data.code,
					({ data, token }: { data: UserData; token: string }) => {
						localStorage.setItem("token", token);
						auth.setAuth({ token, user: data });
					}
				);
			}
		},
		false
	);
};
</script>
<style scoped>
.chat-area {
	position: relative;
	flex: 1;
	min-height: 0;
	display: flex;
	flex-direction: column;
	padding: 0 38px 20px;
}
.chat {
	flex: 1;
	min-height: 0;
	overflow-y: auto;
	padding: 0 0 22px;
	margin: 20px 0;
}
.feed-intro {
	display: flex;
	align-items: center;
	gap: 12px;
	padding: 14px 16px;
	margin-bottom: 13px;
	background: #1c1f34;
	border: 1px solid var(--border);
	border-radius: 11px;
}
.feed-icon {
	width: 34px;
	height: 34px;
	display: grid;
	place-items: center;
	border-radius: 9px;
	color: #c3c5d3;
	background: var(--accent-bg);
	font-size: 19px;
}
.feed-intro strong {
	font-size: 12px;
}
.feed-intro p {
	margin: 3px 0 0;
	color: var(--muted);
	font-size: 11px;
}
.live-label {
	margin-left: auto;
	color: var(--green);
	font-size: 9px;
	letter-spacing: 0.1em;
	font-weight: 750;
	display: flex;
	align-items: center;
	gap: 6px;
}
.live-label i {
	width: 6px;
	height: 6px;
	border-radius: 50%;
	background: var(--green);
}
.message {
	position: relative;
	display: flex;
	gap: 11px;
	align-items: flex-start;
	padding: 9px 12px;
	padding-bottom: 3px;
	margin-top: 6px;
	margin-bottom: 2px;
	border-radius: 8px;
}
.message:hover {
	background: #1c1f34;
}
.message img {
	height: 32px;
	width: 32px;
	border-radius: 50%;
	object-fit: cover;
}
.avatar-spacer {
	width: 32px;
	flex: 0 0 32px;
}
.message-content {
	min-width: 0;
}
.message-details {
	display: flex;
	align-items: baseline;
	gap: 9px;
}
.author-name {
	font-size: 12px;
	font-weight: 650;
}
.message-time {
	color: #85899c;
	font-size: 10px;
}
.message-text {
	margin-top: 4px;
	font-size: 12px;
	line-height: 1.55;
	color: #d2d4dd;
	white-space: pre-wrap;
	overflow-wrap: anywhere;
}
.message.continuation {
	padding-top: 3px;
	padding-bottom: 3px;
	margin: 0;
}
.message.continuation .message-text {
	margin-top: 0;
}
.message.system {
	margin: 3px 0;
	padding: 9px 12px;
	align-items: center;
	border: 1px solid #292c44;
	background: #202339;
}
.system-icon {
	font-size: 16px;
	color: #b3b5c5;
}
.system-text {
	font-size: 11px;
	color: #c1c3cf;
}
.system-time {
	margin-left: auto;
	font-size: 10px;
	color: #85899c;
	white-space: nowrap;
}
.feed-end {
	text-align: center;
	color: #85899c;
	font-size: 10px;
	padding: 18px;
}
.composer {
	height: 50px;
	flex: 0 0 50px;
	display: flex;
	align-items: center;
	gap: 11px;
	padding: 0 9px 0 14px;
	background: #202339;
	border: 1px solid #30334b;
	border-radius: 10px;
	transition: border-color 0.18s, box-shadow 0.18s;
}
.composer:focus-within {
	border-color: #85899c;
	box-shadow: 0 0 0 3px #9899a514;
}
.composer-icon {
	color: #85899c;
	font-size: 18px;
}
.composer input {
	flex: 1;
	min-width: 0;
	border: 0;
	outline: 0;
	background: transparent;
	font-size: 12px;
}
.composer input::placeholder {
	color: #85899c;
}
.composer-hint {
	color: #85899c;
	font-size: 10px;
}
.composer button {
	height: 32px;
	width: 32px;
	border: 0;
	border-radius: 8px;
	background: #41445c;
	color: #fff;
	display: grid;
	place-items: center;
	transition: background 0.18s;
}
.composer button:hover {
	background: #565970;
}
.composer button .material-symbols-outlined {
	font-size: 17px;
}
.login-box {
	flex: 1;
	display: grid;
	place-items: center;
}
.login-card {
	max-width: 330px;
	text-align: center;
	padding: 32px;
	background: #1c1f34;
	border: 1px solid var(--border);
	border-radius: 14px;
}
.login-icon {
	display: grid;
	place-items: center;
	width: 44px;
	height: 44px;
	margin: 0 auto 16px;
	border-radius: 12px;
	color: #c3c5d3;
	background: var(--accent-bg);
}
.login-card h2 {
	margin: 0;
	font-size: 16px;
	letter-spacing: -0.03em;
}
.login-card p {
	color: var(--muted);
	font-size: 12px;
	line-height: 1.5;
}
.login {
	display: inline-flex;
	align-items: center;
	gap: 8px;
	margin-top: 9px;
	border: 0;
	border-radius: 8px;
	background: #41445c;
	color: white;
	padding: 10px 14px;
	font-size: 12px;
	font-weight: 650;
}
.login .material-symbols-outlined {
	font-size: 16px;
}
</style>
