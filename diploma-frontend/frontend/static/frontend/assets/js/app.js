export default {
  data() {
    return {
      categories: [],
      basket: {},
      sales: []
    }
  },

  async mounted() {
    await this.getCategories();
    await this.getBasket();
    await this.getSales();
  },

  methods: {
    async getCategories() {
      try {
        const data = await this.getData('/categories/');
        this.categories = Array.isArray(data) ? data : [];
      } catch (err) {
        console.warn('Ошибка получения категорий', err);
        this.categories = [];
      }
    },

    async getBasket() {
      try {
        const data = await this.getData('/basket/');
        const basket = {};
        if (Array.isArray(data)) {
          data.forEach(item => {
            basket[item.id] = {
              quantity: item.quantity || 0,
              product: item.product || null
            };
          });
        }
        this.basket = basket;
      } catch (err) {
        console.warn('Ошибка при получении корзины', err);
        this.basket = {};
      }
    },

    async addToBasket(item, count = 1) {
      try {
        await this.postData('/basket/', { product: item.id, quantity: count });
        await this.getBasket();
      } catch (err) {
        console.warn('Ошибка при добавлении товара в корзину', err);
      }
    },

    async removeFromBasket(id, count) {
      try {
        await axios.delete('/basket/', {
          data: { id, quantity: count },
          headers: {
            'X-CSRFToken': this.getCookie('csrftoken'),
            'Content-Type': 'application/json',
          }
        });
        await this.getBasket();
      } catch (err) {
        console.warn('Ошибка при удалении товара из корзины', err);
      }
    },

    async signOut() {
      try {
        await this.postData('/api/logout/');
      } catch (err) {
        console.warn('Ошибка при выходе', err);
      } finally {
        location.assign(`/`);
      }
    },

    async getSales(page = 1) {
      try {
        const data = await this.getData('/sales/', { page });
        this.sales = Array.isArray(data.results) ? data.results : [];
      } catch (err) {
        console.warn('Ошибка при получении распродаж', err);
        this.sales = [];
      }
    },

    async getData(url, params = {}) {
      try {
        const res = await axios.get(url, { params });
        return res.data;
      } catch (err) {
        console.error('Ошибка GET запроса', url, err);
        throw err;
      }
    },

    async postData(url, body = {}) {
      try {
        const res = await axios.post(url, body, {
          headers: { 'X-CSRFToken': this.getCookie('csrftoken') }
        });
        return res.data;
      } catch (err) {
        console.error('Ошибка POST запроса', url, err);
        throw err;
      }
    },

    getCookie(name) {
      const match = document.cookie.match(new RegExp('(^| )' + name + '=([^;]+)'));
      return match ? match[2] : null;
    }
  }
}

