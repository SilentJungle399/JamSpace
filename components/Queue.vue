<template>
	<aside class="queue-section">
		<div class="queue-brand">
			<div class="brand-mark"><span class="material-symbols-outlined">graphic_eq</span></div>
			<div>
				<strong>JamSpace</strong
				><small
					>{{ connectedUsers }} listener{{
						connectedUsers !== 1 ? "s" : ""
					}}
					connected</small
				>
			</div>
		</div>
		<div class="queue-heading">
			<div>
				<div class="section-kicker">UP NEXT</div>
				<h2>
					Queue <span>{{ queue.length }}</span>
				</h2>
			</div>
			<button
				class="add-button"
				:class="{ selected: youtubeActive }"
				@click="youtubeActive = !youtubeActive"
				:aria-label="youtubeActive ? 'Close search' : 'Add a track'"
			>
				<span class="material-symbols-outlined">{{ youtubeActive ? "close" : "add" }}</span>
			</button>
		</div>
		<div class="queue-list" v-if="queue.length">
			<div class="queue-result" v-for="(song, index) in queue" :key="song.title + index">
				<div class="queue-number">{{ String(index + 1).padStart(2, "0") }}</div>
				<div class="queue-art">
					<img :src="song.thumbnail" :alt="song.title + ' artwork'" /><button
						class="delete"
						aria-label="Remove from queue"
						@click="$io.emit('queueUpdate', 'removeSong', token, song)"
					>
						<span class="material-symbols-outlined">close</span>
					</button>
				</div>
				<div class="queue-result-desc">
					<div class="queue-result-title" :title="song.title">{{ song.title }}</div>
					<div class="queue-result-artist">{{ song.artist }}</div>
					<div class="queue-added">Added by {{ song.addedBy ?? "Unknown" }}</div>
				</div>
				<span class="duration">{{ song.duration }}</span>
			</div>
		</div>
		<div v-else class="queue-empty">
			<span class="material-symbols-outlined">queue_music</span
			><strong>Your queue is clear</strong><span>Add a track to get the room going.</span
			><button @click="youtubeActive = true">Find a track</button>
		</div>
	</aside>
	<Transition name="search-panel"
		><div class="youtube-search" v-if="youtubeActive">
			<!-- <div class="search-header">
				<div>
					<div class="section-kicker">SEARCH SONGS</div>
					<h2>Add to queue</h2>
				</div>
				<button class="add-button" @click="youtubeActive = false">
					<span class="material-symbols-outlined">close</span>
				</button>
			</div> -->
			<Youtube /></div
	></Transition>
</template>
<script setup lang="ts">
import { useAuth, useQueue, useUsers } from "~/store";
const { $io } = useNuxtApp();
const auth = useAuth();
const queueData = useQueue();
const users = useUsers();
const queue = computed(() => queueData.queue);
const connectedUsers = computed(() => users.knownUsers.length + users.anonUsers);
const token = computed(() => auth.token);
const youtubeActive = ref(false);
</script>
<style scoped>
.queue-section {
	position: fixed;
	inset: 0 auto 96px 0;
	width: 320px;
	background: #1c1f34;
	border-right: 1px solid var(--border);
	display: flex;
	flex-direction: column;
	min-height: 0;
}
.queue-brand {
	height: 88px;
	flex: 0 0 88px;
	padding: 0 25px;
	display: flex;
	gap: 12px;
	align-items: center;
	border-bottom: 1px solid var(--border);
}
.brand-mark {
	width: 36px;
	height: 36px;
	border-radius: 10px;
	background: #2a2d45;
	color: #d0d1dc;
	display: grid;
	place-items: center;
}
.brand-mark .material-symbols-outlined {
	font-size: 21px;
}
.queue-brand strong {
	display: block;
	font-size: 14px;
	letter-spacing: -0.02em;
}
.queue-brand small {
	display: block;
	margin-top: 3px;
	color: #9699aa;
	font-size: 11px;
}
.queue-heading {
	display: flex;
	align-items: center;
	justify-content: space-between;
	padding: 24px 20px 13px 25px;
}
.section-kicker {
	font-size: 10px;
	letter-spacing: 0.12em;
	font-weight: 700;
	color: #9699aa;
}
.queue-heading h2,
.search-header h2 {
	font-size: 18px;
	letter-spacing: -0.035em;
	margin: 5px 0 0;
}
.queue-heading h2 span {
	font-size: 11px;
	color: #9699aa;
	background: #23263e;
	border-radius: 20px;
	padding: 3px 7px;
	margin-left: 5px;
	vertical-align: 2px;
}
.add-button {
	border: 1px solid var(--border);
	background: #1c1f34;
	color: #9699aa;
	width: 34px;
	height: 34px;
	border-radius: 9px;
	display: grid;
	place-items: center;
	transition: 0.18s;
}
.add-button:hover,
.add-button.selected {
	color: #d0d1dc;
	border-color: #55586f;
	background: #2a2d45;
}
.add-button .material-symbols-outlined {
	font-size: 19px;
}
.queue-list {
	overflow-y: auto;
	padding: 4px 12px 18px;
}
.queue-result {
	display: flex;
	align-items: center;
	gap: 10px;
	padding: 9px 8px;
	border-radius: 10px;
	transition: background 0.16s;
}
.queue-result:hover {
	background: #292c44;
}
.queue-number {
	width: 17px;
	text-align: center;
	font-size: 10px;
	color: #85899c;
	font-variant-numeric: tabular-nums;
}
.queue-art {
	height: 43px;
	width: 43px;
	position: relative;
	flex: 0 0 43px;
}
.queue-art img {
	width: 100%;
	height: 100%;
	display: block;
	object-fit: cover;
	border-radius: 6px;
}
.delete {
	position: absolute;
	inset: 0;
	border: 0;
	border-radius: 6px;
	background: #151729d9;
	color: white;
	opacity: 0;
	display: grid;
	place-items: center;
	transition: 0.15s;
}
.queue-result:hover .delete,
.delete:focus-visible {
	opacity: 1;
}
.delete .material-symbols-outlined {
	font-size: 17px;
}
.queue-result-desc {
	min-width: 0;
	flex: 1;
}
.queue-result-title {
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
	font-size: 12px;
	font-weight: 650;
	line-height: 1.45;
}
.queue-result-artist {
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
	margin-top: 2px;
	color: #9699aa;
	font-size: 11px;
}
.queue-added {
	margin-top: 3px;
	color: #85899c;
	font-size: 10px;
}
.duration {
	align-self: flex-start;
	margin-top: 3px;
	color: #9699aa;
	font-size: 10px;
	font-variant-numeric: tabular-nums;
}
.queue-empty {
	margin: auto;
	display: flex;
	align-items: center;
	flex-direction: column;
	text-align: center;
	padding: 24px;
	color: #9699aa;
	font-size: 11px;
}
.queue-empty > .material-symbols-outlined {
	font-size: 30px;
	color: #777b8e;
	margin-bottom: 12px;
}
.queue-empty strong {
	color: #fff;
	font-size: 13px;
}
.queue-empty > span:last-of-type {
	margin-top: 6px;
}
.queue-empty button {
	border: 0;
	background: #2a2d45;
	color: #d0d1dc;
	padding: 8px 12px;
	border-radius: 7px;
	font-size: 11px;
	font-weight: 650;
	margin-top: 15px;
}
.queue-foot {
	margin-top: auto;
	padding: 15px 25px;
	border-top: 1px solid var(--border);
	color: #9699aa;
	font-size: 11px;
	display: flex;
	gap: 8px;
	align-items: center;
}
.live-dot {
	width: 7px;
	height: 7px;
	border-radius: 50%;
	background: #6bc8ad;
	box-shadow: 0 0 0 3px #243d3a;
}
.youtube-search {
	position: fixed;
	z-index: 20;
	left: 320px;
	top: 0;
	bottom: 96px;
	width: min(460px, calc(100vw - 340px));
	background: #1c1f34;
	border-right: 1px solid var(--border);
	box-shadow: 12px 0 28px #0004;
	display: flex;
	flex-direction: column;
}
.search-header {
	display: flex;
	align-items: center;
	height: 88px;
	justify-content: space-between;
	padding: 23px 24px 10px;
	border-bottom: 1px solid var(--border);
}
.search-panel-enter-active,
.search-panel-leave-active {
	transition: transform 0.2s, opacity 0.2s;
}
.search-panel-enter-from,
.search-panel-leave-to {
	transform: translateX(-12px);
	opacity: 0;
}
</style>
