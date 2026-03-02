let lastTimestamp = null;

function fetchEvents() {

    let url = "/events";
    if (lastTimestamp) {
        url += `?since=${lastTimestamp}`;
    }

    fetch(url)
        .then(res => res.json())
        .then(events => {

            if (events.length === 0) return;

            const container = document.getElementById("events");

            events.forEach(event => {

                let message = "";

                if (event.type === "push") {
                    message = `"${event.author}" pushed to "${event.to_branch}"`;
                }

                if (event.type === "pull_request") {
                    message = `"${event.author}" submitted PR from "${event.from_branch}" to "${event.to_branch}"`;
                }

                if (event.type === "merge") {
                    message = `"${event.author}" merged "${event.from_branch}" to "${event.to_branch}"`;
                }

                const div = document.createElement("div");
                div.className = "event-card";
                div.innerText = message;

                container.prepend(div);

                lastTimestamp = event.timestamp;
            });
        });
}

fetchEvents();
setInterval(fetchEvents, 15000);