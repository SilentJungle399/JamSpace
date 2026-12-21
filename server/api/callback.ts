export default defineEventHandler(async (event) => {
	const urlresp = process.env.NODE_ENV === "production" ? "" : process.env.VITE_SOCKET_URL || "http://localhost:3003";
	return `
<html lang="en">
<head>
	<meta charset="UTF-8">
	<title>OAuth Callback</title>
	<script src="https://cdn.socket.io/4.6.0/socket.io.min.js" integrity="sha384-c79GN5VsunZvi+Q/WObgk2in0CbZsHnjEqvFxC5DxHn9lTfNce2WW6h2pH6u/kF+" crossorigin="anonymous"></script>

</head>
<body>
	Authorizing...	

    <script>
		window.addEventListener("message", (event) => {
			event.source.postMessage(
				{
					code: new URLSearchParams(window.location.search).get('code')
				},
				event.origin
			);
		});
    </script>
</body>
</html>
	`;
});
