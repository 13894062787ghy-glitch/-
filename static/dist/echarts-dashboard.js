/* ECharts 数据仪表盘 */

const DashboardCharts = {
  salaryTrend: null,
  deptSalary: null,
  attendanceStats: null,
  stockStatus: null,
  
  init() {
    const salaryTrendEl = document.getElementById('chart-salary-trend');
    const deptSalaryEl = document.getElementById('chart-dept-salary');
    const attendanceEl = document.getElementById('chart-attendance');
    const stockEl = document.getElementById('chart-stock');
    
    if (salaryTrendEl) this.salaryTrend = echarts.init(salaryTrendEl);
    if (deptSalaryEl) this.deptSalary = echarts.init(deptSalaryEl);
    if (attendanceEl) this.attendanceStats = echarts.init(attendanceEl);
    if (stockEl) this.stockStatus = echarts.init(stockEl);
    
    this.resize();
    window.addEventListener('resize', () => this.resize());
    
    this.loadData();
  },
  
  resize() {
    this.salaryTrend && this.salaryTrend.resize();
    this.deptSalary && this.deptSalary.resize();
    this.attendanceStats && this.attendanceStats.resize();
    this.stockStatus && this.stockStatus.resize();
  },
  
  async loadData() {
    try {
      const res = await fetch('/api/dashboard/stats');
      const data = await res.json();
      
      if (this.salaryTrend) this.renderSalaryTrend(data.salary_trend);
      if (this.deptSalary) this.renderDeptSalary(data.dept_salary);
      if (this.attendanceStats) this.renderAttendance(data.attendance);
      if (this.stockStatus) this.renderStock(data.stock);
    } catch (e) {
      console.error('加载仪表盘数据失败:', e);
    }
  },
  
  renderSalaryTrend(data) {
    const option = {
      title: { 
        text: '工资趋势（近12个月）', 
        left: 'center',
        textStyle: { fontSize: 16, fontWeight: 600, color: '#1e293b' }
      },
      tooltip: { 
        trigger: 'axis',
        backgroundColor: 'rgba(255,255,255,0.95)',
        borderColor: '#e2e8f0',
        borderWidth: 1,
        textStyle: { color: '#334155' }
      },
      legend: { 
        data: ['实发工资', '基本工资'], 
        bottom: 0,
        textStyle: { color: '#64748b' }
      },
      grid: { top: 60, left: 70, right: 30, bottom: 50 },
      xAxis: { 
        type: 'category', 
        data: data.months,
        axisLabel: { color: '#64748b', fontSize: 11 },
        axisLine: { lineStyle: { color: '#e2e8f0' } }
      },
      yAxis: { 
        type: 'value',
        axisLabel: { 
          color: '#64748b', 
          fontSize: 11,
          formatter: function(value) {
            if (value >= 10000) return (value / 10000).toFixed(1) + '万';
            return value;
          }
        },
        splitLine: { lineStyle: { color: '#f1f5f9' } }
      },
      series: [
        {
          name: '实发工资',
          type: 'line',
          smooth: true,
          data: data.net_salary,
          areaStyle: { 
            opacity: 0.3,
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(139, 92, 246, 0.4)' },
              { offset: 1, color: 'rgba(139, 92, 246, 0.05)' }
            ])
          },
          itemStyle: { color: '#8b5cf6' },
          lineStyle: { width: 3 },
          symbol: 'circle',
          symbolSize: 6
        },
        {
          name: '基本工资',
          type: 'line',
          smooth: true,
          data: data.base_salary,
          itemStyle: { color: '#06b6d4' },
          lineStyle: { width: 2, type: 'dashed' },
          symbol: 'circle',
          symbolSize: 5
        }
      ]
    };
    this.salaryTrend.setOption(option);
  },
  
  renderDeptSalary(data) {
    const option = {
      title: { 
        text: '部门工资分布', 
        left: 'center',
        textStyle: { fontSize: 16, fontWeight: 600, color: '#1e293b' }
      },
      tooltip: { 
        trigger: 'item', 
        formatter: '{b}: {c} ({d}%)',
        backgroundColor: 'rgba(255,255,255,0.95)',
        borderColor: '#e2e8f0',
        borderWidth: 1,
        textStyle: { color: '#334155' }
      },
      legend: { 
        type: 'scroll', 
        bottom: 0,
        textStyle: { color: '#64748b', fontSize: 11 }
      },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: true,
        itemStyle: { 
          borderRadius: 10, 
          borderColor: '#fff', 
          borderWidth: 3 
        },
        label: { show: false },
        emphasis: {
          label: { show: true, fontSize: 14, fontWeight: 'bold' }
        },
        data: data.map((item, i) => ({
          name: item.name,
          value: item.value,
          itemStyle: { color: this.getColor(i) }
        }))
      }]
    };
    this.deptSalary.setOption(option);
  },
  
  renderAttendance(data) {
    const option = {
      title: { 
        text: '本月考勤统计', 
        left: 'center',
        textStyle: { fontSize: 16, fontWeight: 600, color: '#1e293b' }
      },
      tooltip: { 
        trigger: 'axis',
        backgroundColor: 'rgba(255,255,255,0.95)',
        borderColor: '#e2e8f0',
        borderWidth: 1,
        textStyle: { color: '#334155' }
      },
      grid: { top: 60, left: 50, right: 20, bottom: 50 },
      xAxis: { 
        type: 'category', 
        data: data.labels,
        axisLabel: { color: '#64748b', fontSize: 11 },
        axisLine: { lineStyle: { color: '#e2e8f0' } }
      },
      yAxis: { 
        type: 'value',
        axisLabel: { color: '#64748b', fontSize: 11 },
        splitLine: { lineStyle: { color: '#f1f5f9' } }
      },
      series: [{
        type: 'bar',
        data: data.values,
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#8b5cf6' },
            { offset: 1, color: '#ec4899' }
          ]),
          borderRadius: [8, 8, 0, 0]
        },
        barWidth: '50%'
      }]
    };
    this.attendanceStats.setOption(option);
  },
  
  renderStock(data) {
    const option = {
      title: { 
        text: '库存状态分布', 
        left: 'center',
        textStyle: { fontSize: 16, fontWeight: 600, color: '#1e293b' }
      },
      tooltip: { 
        trigger: 'item', 
        formatter: '{b}: {c} ({d}%)',
        backgroundColor: 'rgba(255,255,255,0.95)',
        borderColor: '#e2e8f0',
        borderWidth: 1,
        textStyle: { color: '#334155' }
      },
      legend: { 
        type: 'scroll', 
        bottom: 0,
        textStyle: { color: '#64748b', fontSize: 11 }
      },
      series: [{
        type: 'pie',
        radius: '60%',
        itemStyle: { borderRadius: 6, borderColor: '#fff', borderWidth: 2 },
        data: data.map((item) => ({
          name: item.name,
          value: item.value,
          itemStyle: { color: this.getStatusColor(item.name) }
        }))
      }]
    };
    this.stockStatus.setOption(option);
  },
  
  getColor(index) {
    const colors = ['#8b5cf6', '#ec4899', '#06b6d4', '#10b981', '#f59e0b', '#ef4444', '#6366f1', '#14b8a6'];
    return colors[index % colors.length];
  },
  
  getStatusColor(status) {
    const map = {
      '正常': '#10b981',
      '在库': '#10b981',
      '预警': '#f59e0b',
      '短缺': '#ef4444',
      '停用': '#9ca3af',
      '出库': '#3b82f6',
      '报废': '#6b7280'
    };
    return map[status] || '#8b5cf6';
  },
  
  refresh() {
    this.loadData();
  }
};

document.addEventListener('DOMContentLoaded', () => {
  if (typeof echarts !== 'undefined' && document.getElementById('chart-salary-trend')) {
    DashboardCharts.init();
  }
});
