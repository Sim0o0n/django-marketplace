var mix = {
  data() {
    return {
      salesCards: [],
      currentPage: 1,
      lastPage: 1,
    };
  },

  methods: {
    async getSales(page = 1) {
      try {
        const data = await this.getData("/api/sales/", { page });
        this.salesCards = Array.isArray(data.results) ? data.results : [];
        this.currentPage = page;
        this.lastPage = data.count && data.results ? Math.ceil(data.count / data.results.length) : 1;
      } catch (err) {
        console.warn("Ошибка при получении распродаж", err);
        this.salesCards = [];
      }
    },
  },

  mounted() {
    this.getSales();
  },
};
