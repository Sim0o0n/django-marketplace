const { createApp } = Vue

createApp({
    delimiters: ['${', '}$'],
    methods: {
        getCookie(name) {
            let cookieValue = null
            if (document.cookie && document.cookie !== '') {
                const cookies = document.cookie.split(';')
                for (let cookie of cookies) {
                    cookie = cookie.trim()
                    if (cookie.startsWith(name + '=')) {
                        cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
                        break
                    }
                }
            }
            return cookieValue
        },

        postData(url, payload, headers = {}) {
            return axios.post(url, payload, {
                headers: { 'X-CSRFToken': this.getCookie('csrftoken'), ...headers }
            }).then(response => ({ data: response.data, status: response.status }))
              .catch(error => {
                  console.warn(`Метод '${url}' вернул статус код ${error.response?.status}`)
                  throw new Error()
              })
        },

        getData(url, payload) {
            return axios.get(url, { params: payload })
                .then(response => response.data)
                .catch(() => {
                    console.warn(`Метод '${url}' не реализован`)
                    throw new Error('no "get" method')
                })
        },

        search() {
            location.assign(`/catalog/?filter=${this.searchText}`)
        },

        getCategories() {
            this.getData('/api/categories/')
                .then(data => { this.categories = data })
                .catch(() => {
                    console.warn('Ошибка получения категорий')
                    this.categories = []
                })
        },

        getBasket() {
            this.getData('/api/cart/')
                .then(data => {
                    const basket = {}
                    data.forEach(item => {
                        basket[item.id] = { ...item }
                    })
                    this.basket = basket
                })
                .catch(() => {
                    console.warn('Ошибка при получении корзины')
                    this.basket = {}
                })
        },

        addToBasket(item, count = 1) {
            const { id } = item
            this.postData('/api/cart/', { product: id, quantity: count })
                .then(() => this.getBasket())
                .catch(() => console.warn('Ошибка при добавлении товара в корзину'))
        },

        removeFromBasket(id, count) {
            axios.delete('/api/cart/', {
                data: JSON.stringify({ id, quantity: count }),
                headers: {
                    'X-CSRFToken': this.getCookie('csrftoken'),
                    'Content-Type': 'application/json',
                }
            }).then(() => this.getBasket())
              .catch(() => console.warn('Ошибка при удалении товара из корзины'))
        },

        signOut() {
            this.postData('/api/api/logout/').finally(() => location.assign(`/`))
        },
    },

    computed: {
        basketCount() {
            return Object.values(this.basket || {}).reduce((acc, { quantity, product }) => {
                acc.count += quantity
                acc.price += quantity * product.price
                return acc
            }, { count: 0, price: 0 })
        },
    },

    data() {
        return {
            categories: [],
            basket: {},
            searchText: '',
            sortRules: [
                { id: 'rating', title: 'Популярности' },
                { id: 'price', title: 'Цене' },
                { id: 'reviews', title: 'Отзывам' },
                { id: 'date', title: 'Новизне' },
            ],
        }
    },

    mounted() {
        this.getCategories()
        this.getBasket()
    },
}).mount('#site')
