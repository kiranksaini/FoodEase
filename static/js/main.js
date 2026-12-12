const foodImages = [
	"/static/images/food1.jpg",
	"/static/images/food2.jpg",
	"/static/images/food3.jpg",
	"/static/images/food4.jpg",
	"/static/images/food5.jpg",
	"/static/images/food6.jpg",
	"/static/images/food7.jpg",
];

let currentSlide = 0;

const foodSlide = document.getElementById("foodSlide");
const dots = document.querySelectorAll(".dot");

function showSlide(index) {
	currentSlide = index;

	foodSlide.style.opacity = "0";

	setTimeout(() => {
		foodSlide.src = foodImages[currentSlide];
		foodSlide.style.opacity = "1";
	}, 250);

	dots.forEach((dot, i) => {
		dot.classList.toggle("active", i === currentSlide);
	});
}

function nextSlide() {
	currentSlide++;

	if (currentSlide >= foodImages.length) {
		currentSlide = 0;
	}

	showSlide(currentSlide);
}

function previousSlide() {
	currentSlide--;

	if (currentSlide < 0) {
		currentSlide = foodImages.length - 1;
	}

	showSlide(currentSlide);
}

/* Automatic slideshow - changes every 2.5 seconds */

setInterval(() => {
	nextSlide();
}, 2000);
