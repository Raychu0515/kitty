<template>
  <div class="app">
    <!-- 登录页面 -->
    <div v-if="!loggedIn" class="login-page">
      <div class="login-container">
        <img src="/bg2.gif" class="kitty-logo" />
        <h1 class="login-title">宝宝你来啦</h1>
        <p class="login-sub">来财来财 🐾</p>
        <input class="login-input" v-model="loginForm.username" placeholder="Username" />

        <div class="password-wrapper">
          <input :type="showPwd ? 'text' : 'password'" class="login-input pwd-input" v-model="loginForm.password" placeholder="Password" />
        </div>

        <button class="login-btn" @click="handleLogin">登录</button>
      </div>
    </div>

    <!-- 主应用内容 -->
    <div v-else>
      <!-- 头部标题 -->
      <header class="header">
        <div class="header-content">
          <h1 class="title">
            Hello <span class="kitty-text"><span class="kitty-background"></span>Kitty</span>
          </h1>
          <button v-if="loggedIn" class="logout-btn" @click="handleLogout">
            <span class="button_top" v-html="logoutSvg"></span>
          </button>
        </div>
      </header>

      <div class="container">
        <!-- 产品产能模块 -->
        <section class="section">
          <div class="section-header">
            <div class="section-left">
              <h2 class="section-title">产品产能</h2>
              <span class="section-count">{{ filteredProducts.length }}</span>
            </div>
            <button class="section-btn" @click="showAddProductModal = true">
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-circle-plus-icon lucide-circle-plus">
                <circle cx="12" cy="12" r="10"/>
                <path d="M8 12h8"/>
                <path d="M12 8v8"/>
              </svg>
            </button>
          </div>
          
          <div class="radio-inputs">
            <label class="radio">
              <input 
                type="radio" 
                name="product-radio" 
                :checked="productActiveTab === '全部'"
                @change="switchTab('全部', 'product')"
              />
              <span class="name">全部</span>
            </label>
            <label class="radio">
              <input 
                type="radio" 
                name="product-radio" 
                :checked="productActiveTab === '不足'"
                @change="switchTab('不足', 'product')"
              />
              <span class="name">不足</span>
            </label>
            <label class="radio">
              <input 
                type="radio" 
                name="product-radio" 
                :checked="productActiveTab === '告罄'"
                @change="switchTab('告罄', 'product')"
              />
              <span class="name">告罄</span>
            </label>
          </div>

          <div class="product-grid" v-if="filteredProducts.length > 0">
            <div 
              v-for="product in filteredProducts" 
              :key="product.id"
              class="product-card" 
              @click="handleCardClick('产品', product)"
            >
              <div class="product-info">
                <h3 class="product-name">{{ product.name }}</h3>
                <p class="product-desc">{{ getProductDescription(product) }}</p>
              </div>
              <div class="availability-badge" :class="getProductBadgeClass(product)">
                <span class="availability-text">可用</span>
                <span class="availability-count">{{ product.available }}</span>
              </div>
            </div>
          </div>
          
          <!-- 产品空状态 -->
          <div v-else class="empty-state">
            <img src="/hello-kitty.gif" alt="暂无数据" class="empty-gif" />
            <p class="empty-text">{{ getEmptyText('product', productActiveTab) }}</p>
          </div>
        </section>

        <!-- 材料管理模块 -->
        <section class="section">
          <div class="section-header">
            <div class="section-left">
              <h2 class="section-title">材料管理</h2>
              <span class="section-count">{{ filteredMaterials.length }}</span>
            </div>
            <button class="section-btn" @click="handleMaterialPurchase">
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-shopping-cart-icon lucide-shopping-cart">
                <circle cx="8" cy="21" r="1"/>
                <circle cx="19" cy="21" r="1"/>
                <path d="M2.05 2.05h2l2.66 12.42a2 2 0 0 0 2 1.58h9.78a2 2 0 0 0 1.95-1.57l1.65-7.43H5.12"/>
              </svg>
            </button>
          </div>
          
          <div class="radio-inputs">
            <label class="radio">
              <input 
                type="radio" 
                name="material-radio" 
                :checked="materialActiveTab === '全部'"
                @change="switchTab('全部', 'material')"
              />
              <span class="name">全部</span>
            </label>
            <label class="radio">
              <input 
                type="radio" 
                name="material-radio" 
                :checked="materialActiveTab === '不足'"
                @change="switchTab('不足', 'material')"
              />
              <span class="name">不足</span>
            </label>
            <label class="radio">
              <input 
                type="radio" 
                name="material-radio" 
                :checked="materialActiveTab === '告罄'"
                @change="switchTab('告罄', 'material')"
              />
              <span class="name">告罄</span>
            </label>
          </div>

          <div class="material-grid" v-if="filteredMaterials.length > 0">
            <div 
              v-for="material in filteredMaterials" 
              :key="material.id"
              class="material-card" 
              @click="handleCardClick('材料', material)"
            >
              <div class="material-info">
                <h3 class="material-name">{{ material.name }}</h3>
                <p class="material-date">{{ material.lastImport ? `最后次进货 ${material.lastImport}` : '暂无进货记录' }}</p>
              </div>
              <div class="material-stock" :class="getMaterialStockClass(material)">
                <span class="stock-text">可用</span>
                <span class="stock-count">{{ material.available }}</span>
              </div>
            </div>
          </div>
          
          <!-- 材料空状态 -->
          <div v-else class="empty-state">
            <img src="/hello-kitty.gif" alt="暂无数据" class="empty-gif" />
            <p class="empty-text">{{ getEmptyText('material', materialActiveTab) }}</p>
          </div>
        </section>

        <!-- 在途物流模块 -->
        <section class="section">
          <div class="section-header">
            <h2 class="section-title">在途物流</h2>
            <span class="section-count">3</span>
          </div>

          <div class="logistics-list">
            <div 
              v-for="logistics in logisticsList" 
              :key="logistics.id"
              class="logistics-item"
            >
              <!-- 头部行：Logo + 标题 + 收货按钮 -->
              <div class="logistics-header">
                <div class="logistics-icon">
                  <img 
                    :src="getLogisticsLogo(logistics.company)" 
                    :alt="logistics.company"
                    class="logistics-logo"
                    @error="handleImageError"
                  />
                </div>
                <div class="logistics-title-container">
                  <h3 class="logistics-title">{{ logistics.companyDisplayName || logistics.location }}</h3>
                </div>
                <button class="receive-btn uiverse" @click="receiveGoods(logistics)">
                  <div class="wrapper">
                    <span>收货</span>
                    <div class="circle circle-12"></div>
                    <div class="circle circle-11"></div>
                    <div class="circle circle-10"></div>
                    <div class="circle circle-9"></div>
                    <div class="circle circle-8"></div>
                    <div class="circle circle-7"></div>
                    <div class="circle circle-6"></div>
                    <div class="circle circle-5"></div>
                    <div class="circle circle-4"></div>
                    <div class="circle circle-3"></div>
                    <div class="circle circle-2"></div>
                    <div class="circle circle-1"></div>
                  </div>
                </button>
              </div>
              
              <!-- 详细信息行 -->
              <div class="logistics-details">
                <div class="logistics-info">
                  <p class="logistics-desc">{{ logistics.items }}</p>
                  <p class="logistics-tracking">单号: {{ logistics.trackingNumber }}</p>
                  <div class="logistics-tracking" v-if="logistics.latestTrace">
                    <div class="tracking-content">
                      <div class="tracking-info">
                        <p class="tracking-time">{{ logistics.latestTrace.acceptTime }}</p>
                        <p class="tracking-station">{{ logistics.latestTrace.acceptStation }}</p>
                        <p class="tracking-remark">{{ logistics.latestTrace.remark }}</p>
                      </div>
                      <button class="refresh-btn" @click.stop="refreshLogisticsInfo(logistics)" title="刷新物流信息">
                        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                          <polyline points="23,4 23,10 17,10"></polyline>
                          <polyline points="1,20 1,14 7,14"></polyline>
                          <path d="M20.49,9A9,9,0,0,0,5.64,5.64L1,10"></path>
                          <path d="M3.51,15a9,9,0,0,0,14.85,3.36L23,14"></path>
                        </svg>
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </section>
      </div>

      <!-- 添加商品弹出页面 -->
      <div v-if="showAddProductModal" class="modal-overlay" @click="closeModal">
        <div class="modal-content" @click.stop>
          <!-- 页面头部 -->
          <div class="modal-header">
            <button class="modal-close-btn" @click="closeModal">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
            <h2 class="modal-title">添加商品</h2>
            <button class="modal-save-btn" @click="saveProduct">保存</button>
          </div>

          <!-- 表单内容 -->
          <div class="modal-body">
            <form @submit.prevent="saveProduct">
              <!-- 商品名称 -->
              <div class="form-group">
                <label class="form-label">商品名称</label>
                <input 
                  v-model="newProduct.name" 
                  type="text" 
                  class="form-input" 
                  placeholder="请输入商品名称"
                  required
                />
              </div>

              <!-- 商品售价 -->
              <div class="form-group">
                <label class="form-label">商品售价</label>
                <input 
                  v-model="newProduct.price" 
                  type="number" 
                  step="0.01"
                  class="form-input" 
                  placeholder="请输入售价"
                  required
                />
              </div>

              <!-- 材料列表 -->
              <div class="form-group">
                <div class="materials-header">
                  <label class="form-label">所需材料</label>
                  <button type="button" class="add-material-btn" @click="addMaterial">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                      <line x1="12" y1="5" x2="12" y2="19"></line>
                      <line x1="5" y1="12" x2="19" y2="12"></line>
                    </svg>
                    添加材料
                  </button>
                </div>
                
                <div class="materials-list">
                  <div 
                    v-for="(material, index) in newProduct.materials" 
                    :key="index"
                    class="material-item"
                  >
                    <div class="material-inputs">
                      <input 
                        v-model="material.name" 
                        type="text" 
                        class="form-input material-name-input" 
                        placeholder="材料名称"
                        required
                      />
                      <input 
                        v-model="material.quantity" 
                        type="number" 
                        min="1"
                        class="form-input material-quantity-input" 
                        placeholder="数量"
                        required
                      />
                    </div>
                    <button 
                      type="button" 
                      class="remove-material-btn" 
                      @click="removeMaterial(index)"
                      v-if="newProduct.materials.length > 1"
                    >
                      <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <line x1="18" y1="6" x2="6" y2="18"></line>
                        <line x1="6" y1="6" x2="18" y2="18"></line>
                      </svg>
                    </button>
                  </div>
                </div>
              </div>
            </form>
          </div>
        </div>
      </div>

      <!-- 材料采购弹出页面 -->
      <div v-if="showPurchaseModal" class="modal-overlay" @click="closePurchaseModal">
        <div class="modal-content purchase-modal" @click.stop>
          <!-- 页面头部 -->
          <div class="modal-header">
            <button class="modal-close-btn" @click="closePurchaseModal">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
            <h2 class="modal-title">材料采购</h2>
            <button class="modal-save-btn" @click="completePurchase">完成</button>
          </div>

          <!-- 表单内容 -->
          <div class="modal-body">
            <form @submit.prevent="completePurchase">
              <!-- 物流单号 -->
              <div class="form-group">
                <label class="form-label">物流单号</label>
                <input 
                  v-model="newPurchase.trackingNumber" 
                  type="text" 
                  class="form-input" 
                  placeholder="请输入物流单号"
                  required
                />
              </div>

              <!-- 选择材料 -->
              <div class="form-group">
                <label class="form-label">选择采购材料</label>
                <div class="materials-selection">
                  <div 
                    v-for="material in materialList" 
                    :key="material.id"
                    class="material-selection-item"
                    :class="{ 'selected': isMaterialSelected(material.id) }"
                    @click="toggleMaterialSelection(material)"
                  >
                    <div class="material-selection-info">
                      <h4 class="material-selection-name">{{ material.name }}</h4>
                      <p class="material-selection-stock">当前库存: {{ material.available }}</p>
                    </div>
                    <div class="material-selection-controls" v-if="isMaterialSelected(material.id)">
                      <label class="quantity-label">采购数量:</label>
                      <input 
                        v-model="getSelectedMaterial(material.id).quantity" 
                        type="number" 
                        min="1"
                        class="quantity-input" 
                        @click.stop
                      />
                    </div>
                    <div class="material-selection-checkbox">
                      <div class="checkbox" :class="{ 'checked': isMaterialSelected(material.id) }">
                        <svg v-if="isMaterialSelected(material.id)" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                          <polyline points="20,6 9,17 4,12"></polyline>
                        </svg>
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </form>
          </div>
        </div>
      </div>

      <!-- 产品销售弹出页面 -->
      <div v-if="showSalesModal" class="modal-overlay" @click="closeSalesModal">
        <div class="modal-content sales-modal" @click.stop>
          <!-- 页面头部 -->
          <div class="modal-header">
            <button class="modal-close-btn" @click="closeSalesModal">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <line x1="18" y1="6" x2="6" y2="18"></line>
                <line x1="6" y1="6" x2="18" y2="18"></line>
              </svg>
            </button>
            <h2 class="modal-title">产品销售</h2>
            <div class="modal-header-spacer"></div>
          </div>

          <!-- 页面主体 -->
          <div class="modal-body">
            <!-- 产品信息 -->
            <div class="product-preview" v-if="currentProduct">
              <div class="product-preview-info">
                <h3 class="product-preview-name">{{ currentProduct.name }}</h3>
                <p class="product-preview-desc">{{ currentProduct.description }}</p>
                <p class="product-preview-stock">当前库存: <span class="stock-count">{{ currentProduct.available }}</span> 件</p>
              </div>
            </div>

            <!-- 销售表单 -->
            <form @submit.prevent="processSale" class="sales-form">
              <div class="form-group">
                <label class="form-label">销售数量</label>
                <div class="quantity-control">
                  <button type="button" class="quantity-btn" @click="newSale.quantity = Math.max(1, newSale.quantity - 1)">-</button>
                  <input 
                    type="number" 
                    v-model="newSale.quantity" 
                    class="quantity-input"
                    min="1"
                    :max="currentProduct?.available || 1"
                    required
                  />
                  <button type="button" class="quantity-btn" @click="newSale.quantity = Math.min(currentProduct?.available || 1, newSale.quantity + 1)">+</button>
                </div>
              </div>

              <div class="form-group">
                <label class="form-label">销售日期</label>
                <input 
                  type="date" 
                  v-model="newSale.date" 
                  class="form-input"
                  required
                />
              </div>

              <!-- 材料消耗预览 -->
              <div class="material-consumption" v-if="currentProduct?.materials">
                <h4 class="consumption-title">材料消耗预览</h4>
                <div class="consumption-list">
                  <div 
                    v-for="material in currentProduct.materials" 
                    :key="material.name"
                    class="consumption-item"
                  >
                    <span class="consumption-material">{{ material.name }}</span>
                    <span class="consumption-amount">{{ material.quantity * newSale.quantity }} 个</span>
                  </div>
                </div>
              </div>

              <button type="submit" class="modal-save-btn">
                确认销售
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed, watch } from 'vue'

// 响应式数据
const activeTab = ref('全部')
const productActiveTab = ref('全部')
const materialActiveTab = ref('全部')

// 添加商品弹窗相关数据
const showAddProductModal = ref(false)
const newProduct = ref({
  name: '',
  price: '',
  materials: [
    { name: '', quantity: 1 }
  ]
})

// 材料采购弹窗相关数据
const showPurchaseModal = ref(false)
const newPurchase = ref({
  trackingNumber: '',
  selectedMaterials: []
})

// 产品销售弹窗相关数据
const showSalesModal = ref(false)
const currentProduct = ref(null)
const newSale = ref({
  productId: null,
  productName: '',
  quantity: 1,
  date: ''
})

// 销售记录数据
const salesRecords = ref([
  // 示例销售记录
  {
    id: 1,
    productId: 1,
    productName: '产品1',
    quantity: 5,
    date: '2024-01-14',
    timestamp: '2024-01-14 15:30:20'
  },
  {
    id: 2,
    productId: 2,
    productName: '产品2',
    quantity: 10,
    date: '2024-01-13',
    timestamp: '2024-01-13 10:15:45'
  }
])

// 后端API配置
const BACKEND_CONFIG = {
  baseUrl: 'http://localhost:8080',
  endpoints: {
    identify: '/express/identify',
    track: '/express/track',
    test: '/express/test'
  }
}

// 通用请求封装
const apiFetch = (path, options = {}) => fetch(`${BACKEND_CONFIG.baseUrl}${path}`, options)

// 物流公司编码映射
const expressCodeMap = {
  'jitu': 'JT',
  'shentong': 'STO', 
  'yuantong': 'YTO',
  'shunfeng': 'SF',
  'yunda': 'YD',
  'zhongtong': 'ZTO'
}

// 智能识别快递公司规则 - 根据快递鸟文档优化
const trackingPatterns = {
  'SF': {
    patterns: [/^SF\d{12}$/i, /^\d{12}$/],
    name: 'shunfeng',
    displayName: '顺丰速运',
    code: 'SF'
  },
  'YTO': {
    patterns: [/^YT\d{13}$/i, /^YTO\d+$/i],
    name: 'yuantong', 
    displayName: '圆通速递',
    code: 'YTO'
  },
  'STO': {
    patterns: [/^STO\d{12}$/i, /^STO\d+$/i],
    name: 'shentong',
    displayName: '申通快递',
    code: 'STO'
  },
  'ZTO': {
    patterns: [/^ZTO\d{12}$/i, /^ZTO\d+$/i],
    name: 'zhongtong',
    displayName: '中通快递',
    code: 'ZTO'
  },
  'YD': {
    patterns: [
      /^YD\d+$/i,                    // YD开头
      /^43\d{11,12}$/,              // 43开头的12-13位
      /^44\d{11,12}$/,              // 44开头的12-13位  
      /^45\d{11,12}$/,              // 45开头的12-13位
      /^46\d{11,12}$/,              // 46开头的12-13位
      /^47\d{11,12}$/,              // 47开头的12-13位
      /^77\d{12,13}$/,              // 77开头的14-15位（匹配您的单号）
      /^7771\d{11}$/,               // 7771开头的15位
      /^7772\d{11}$/,               // 7772开头的15位
    ],
    name: 'yunda',
    displayName: '韵达快递',
    code: 'YD'
  },
  'JT': {
    patterns: [/^JT\d{13}$/i, /^JT\d+$/i],
    name: 'jitu',
    displayName: '极兔速递',
    code: 'JT'
  },
  'EMS': {
    patterns: [/^[A-Z]{2}\d{9}[A-Z]{2}$/i, /^E\d{12}$/i],
    name: 'ems',
    displayName: 'EMS中国邮政',
    code: 'EMS'
  },
  'HTKY': {
    patterns: [/^\d{10,12}$/], // 百世快递：10-12位数字
    name: 'huitongkuaidi',
    displayName: '百世快递',
    code: 'HTKY'
  }
}

// 通过后端API识别快递公司
const identifyExpressCompany = async (trackingNumber) => {
  try {
    const response = await fetch(`${BACKEND_CONFIG.baseUrl}${BACKEND_CONFIG.endpoints.identify}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ trackingNumber })
    })
    
    const result = await response.json()
    
    if (result.success) {
      console.log(`🎯 后端识别成功: ${trackingNumber} -> ${result.data.displayName} (${result.data.code})`)
      return {
        code: result.data.code,
        company: result.data.name,
        displayName: result.data.displayName
      }
    } else {
      console.error('后端识别失败:', result.error)
      return localIdentifyExpressCompany(trackingNumber)
    }
  } catch (error) {
    console.error('识别API调用失败:', error)
    // 回退到本地识别
    return localIdentifyExpressCompany(trackingNumber)
  }
}

// 本地快递识别（作为后备）
const localIdentifyExpressCompany = (trackingNumber) => {
  // 移除空格和转换为大写
  const cleanNumber = trackingNumber.replace(/\s/g, '').toUpperCase()
  
  // 根据单号特征识别
  for (const [code, info] of Object.entries(trackingPatterns)) {
    for (const pattern of info.patterns) {
      if (pattern.test(cleanNumber)) {
        return {
          code: info.code,
          company: info.name,
          displayName: info.displayName
        }
      }
    }
  }
  
  // 如果无法识别，根据单号长度和前缀进行推测
  if (cleanNumber.startsWith('SF')) return { code: 'SF', company: 'shunfeng', displayName: '顺丰速运' }
  if (cleanNumber.startsWith('YT')) return { code: 'YTO', company: 'yuantong', displayName: '圆通速递' }
  if (cleanNumber.startsWith('ST')) return { code: 'STO', company: 'shentong', displayName: '申通快递' }
  if (cleanNumber.startsWith('ZT')) return { code: 'ZTO', company: 'zhongtong', displayName: '中通快递' }
  if (cleanNumber.startsWith('YD')) return { code: 'YD', company: 'yunda', displayName: '韵达快递' }
  if (cleanNumber.startsWith('JT')) return { code: 'JT', company: 'jitu', displayName: '极兔速递' }
  
  // 默认返回申通
  return { code: 'STO', company: 'shentong', displayName: '申通快递' }
}

// 获取物流公司logo
const getLogisticsLogo = (company) => {
  return `/${company}.svg`
}

// 产品数据
const productList = ref([])

// 材料数据
const materialList = ref([])

// 物流数据
const logisticsList = ref([])

// iOS风格的震动反馈
const hapticFeedback = (style = 'light') => {
  if (window.navigator && window.navigator.vibrate) {
    const patterns = {
      light: [10],
      medium: [20],
      heavy: [30, 10, 30]
    }
    window.navigator.vibrate(patterns[style] || patterns.light)
  }
}

// 切换标签页
const switchTab = (tab, section = 'product') => {
  hapticFeedback('light')
  if (section === 'product') {
    productActiveTab.value = tab
  } else if (section === 'material') {
    materialActiveTab.value = tab
  }
}

// 计算属性
const filteredProducts = computed(() => {
  if (productActiveTab.value === '全部') {
    return productList.value
  } else if (productActiveTab.value === '不足') {
    return productList.value.filter(product => product.available > 0 && product.available < 50)
  } else if (productActiveTab.value === '告罄') {
    return productList.value.filter(product => product.available === 0)
  }
  return productList.value
})

const filteredMaterials = computed(() => {
  if (materialActiveTab.value === '全部') {
    return materialList.value
  } else if (materialActiveTab.value === '不足') {
    return materialList.value.filter(material => material.available > 0 && material.available < 50)
  } else if (materialActiveTab.value === '告罄') {
    return materialList.value.filter(material => material.available === 0)
  }
  return materialList.value
})

// 产品和材料状态判断
const getProductBadgeClass = (product) => {
  if (product.available >= 50) return 'available'
  if (product.available > 0) return 'limited'
  return 'warning'
}

const getMaterialStockClass = (material) => {
  if (material.available >= 50) return 'good'
  if (material.available > 0) return 'warning'
  return 'low'
}

// 生成产品描述（包含材料不足信息）
const getProductDescription = (product) => {
  if (!product.materials || product.materials.length === 0) {
    return '无配件信息'
  }
  
  const totalMaterials = product.materials.reduce((sum, m) => sum + m.quantity, 0)
  
  // 检查哪些材料不足
  const insufficientMaterials = product.materials.filter(productMaterial => {
    const materialInStock = materialList.value.find(m => m.name === productMaterial.name)
    return !materialInStock || materialInStock.available < productMaterial.quantity
  })
  
  if (insufficientMaterials.length === 0) {
    return `${totalMaterials}件材料组成`
  } else {
    return `${totalMaterials}件材料组成，${insufficientMaterials.length}材料不足`
  }
}

// 获取空状态文本
const getEmptyText = (type, activeTab) => {
  const typeText = type === 'product' ? '商品' : '材料'
  
  if (activeTab === '全部') {
    return `暂无${typeText}数据`
  } else if (activeTab === '不足') {
    return `暂无库存不足的${typeText}`
  } else if (activeTab === '告罄') {
    return `暂无告罄的${typeText}`
  }
  
  return `暂无${typeText}数据`
}

// 快递公司映射
const logisticsCompanyMap = {
  'jitu': '极兔速递',
  'shentong': '申通快递', 
  'yuantong': '圆通速递',
  'shunfeng': '顺丰速运',
  'yunda': '韵达快递',
  'zhongtong': '中通快递'
}

// 获取快递公司中文名称
const getCompanyName = (company) => {
  return logisticsCompanyMap[company] || company
}

// 图片加载错误处理
const handleImageError = (event) => {
  console.warn('物流Logo加载失败:', event.target.src)
  // 设置默认背景色或图标
  const icon = event.target.parentElement
  icon.style.background = 'linear-gradient(135deg, #6c7b7f 0%, #8a9a9d 100%)'
  icon.innerHTML = '<span style="color: white; font-size: 12px; font-weight: 600;">物流</span>'
}

// 收货操作
const receiveGoods = (logistics) => {
  hapticFeedback('success')
  
  console.log(`收货 ${getCompanyName(logistics.company)} 包裹:`, {
    单号: logistics.trackingNumber,
    货物: logistics.items,
    来源: logistics.location,
    状态: logistics.status
  })
  
  // 1. 更新材料库存
  if (logistics.materials && logistics.materials.length > 0) {
    logistics.materials.forEach(materialItem => {
      const materialIndex = materialList.value.findIndex(m => m.name === materialItem.name)
      if (materialIndex > -1) {
        // 增加库存
        materialList.value[materialIndex].available += materialItem.quantity
        // 更新进货时间
        materialList.value[materialIndex].lastImport = new Date().toLocaleDateString('zh-CN')
        console.log(`✅ ${materialItem.name} 库存增加 ${materialItem.quantity}，当前库存: ${materialList.value[materialIndex].available}`)
      } else {
        // 新材料，添加到材料列表
        const newMaterialId = Math.max(...materialList.value.map(m => m.id), 0) + 1
        materialList.value.push({
          id: newMaterialId,
          name: materialItem.name,
          available: materialItem.quantity,
          lastImport: new Date().toLocaleDateString('zh-CN'),
          status: materialItem.quantity >= 50 ? 'sufficient' : materialItem.quantity > 0 ? 'warning' : 'insufficient'
        })
        console.log(`✅ 新材料 ${materialItem.name} 已添加，库存: ${materialItem.quantity}`)
      }
    })
  }
  
  // 2. 重新计算产品产能
  recalculateProductCapacity()
  
  // 3. 从物流列表中移除
  const index = logisticsList.value.findIndex(item => item.id === logistics.id)
  if (index > -1) {
    logisticsList.value.splice(index, 1)
    console.log('✅ 收货成功，已从物流列表中移除')
  }
  
  // 4. 显示成功提示
  const receivedItems = logistics.materials?.map(m => `${m.name}(+${m.quantity})`).join(', ') || logistics.items
  setTimeout(() => {
    alert(`收货成功！\n收到材料: ${receivedItems}\n材料库存已更新，产品产能已重新计算。`)
  }, 300)
}

// 重新计算产品产能
const recalculateProductCapacity = () => {
  productList.value.forEach(product => {
    // 计算该产品能生产的最大数量
    let maxProducible = Infinity
    
    product.materials.forEach(requiredMaterial => {
      const materialInStock = materialList.value.find(m => m.name === requiredMaterial.name)
      if (materialInStock) {
        const possibleCount = Math.floor(materialInStock.available / requiredMaterial.quantity)
        maxProducible = Math.min(maxProducible, possibleCount)
      } else {
        maxProducible = 0 // 如果材料不存在，产能为0
      }
    })
    
    // 更新产品可用数量
    if (maxProducible === Infinity) {
      maxProducible = 0
    }
    
    const oldAvailable = product.available
    product.available = maxProducible
    
    console.log(`📊 ${product.name} 产能更新: ${oldAvailable} → ${maxProducible}`)
  })
  
  console.log('✅ 所有产品产能已重新计算')
}

// 测试快递识别功能
const testExpressIdentification = async () => {
  const testNumbers = [
    '464499663516841', // 您的真实韵达单号（15位）
    '777185084295801', // 另一个韵达单号（15位）
    '77718508429580',  // 您提到的韵达单号（14位）
    'SF1234567890123', // 顺丰
    'STO1234567890123', // 申通
    'YTO1234567890123', // 圆通
    'ZTO1234567890123', // 中通
    'JT1234567890123' // 极兔
  ]
  
  console.log('🧪 快递识别测试 (通过后端API):')
  for (const number of testNumbers) {
    const result = await identifyExpressCompany(number)
    console.log(`📦 ${number} (${number.length}位) → ${result.displayName} (${result.code})`)
  }
  
  // 测试真实API调用您的韵达单号
  console.log('\n🌐 测试您的真实韵达单号:')
  const result = await trackExpressPackage('464499663516841', 'YD')
  console.log('📋 API调用结果:', result)
}

// iOS风格的卡片点击
const handleCardClick = (type, item) => {
  hapticFeedback('light')
  console.log(`点击${type}:`, item)
  
  if (type === '产品') {
    // 打开产品销售弹窗
    if (item.available <= 0) {
      alert('该产品库存不足，无法销售')
      return
    }
    openSalesModal(item)
  } else if (type === '材料') {
    // 材料点击可以用于查看详情或其他操作
    console.log('材料详情:', item)
  }
}

// 材料采购按钮点击
const handleMaterialPurchase = () => {
  hapticFeedback('medium')
  showPurchaseModal.value = true
}

// 打开销售弹窗
const openSalesModal = (product) => {
  currentProduct.value = product
  newSale.value = {
    productId: product.id,
    productName: product.name,
    quantity: 1,
    date: new Date().toISOString().split('T')[0] // 今天的日期
  }
  showSalesModal.value = true
  hapticFeedback('medium')
}

// 关闭销售弹窗
const closeSalesModal = () => {
  showSalesModal.value = false
  resetSalesForm()
}

// 重置销售表单
const resetSalesForm = () => {
  currentProduct.value = null
  newSale.value = {
    productId: null,
    productName: '',
    quantity: 1,
    date: ''
  }
}

// 监听销售数量变化，确保值有效
watch(() => newSale.value.quantity, (newQuantity) => {
  if (newQuantity < 1) {
    newSale.value.quantity = 1
  } else if (currentProduct.value && newQuantity > currentProduct.value.available) {
    newSale.value.quantity = currentProduct.value.available
  }
  // 确保数量是整数
  newSale.value.quantity = Math.floor(Number(newSale.value.quantity)) || 1
})

// 处理产品销售
const processSale = () => {
  // 验证销售数量
  const saleQuantity = parseInt(newSale.value.quantity)
  if (!saleQuantity || saleQuantity <= 0) {
    alert('请输入有效的销售数量')
    return
  }
  
  if (saleQuantity > currentProduct.value.available) {
    alert('销售数量不能超过可用库存')
    return
  }
  
  // 检查材料库存是否充足
  if (currentProduct.value.materials) {
    for (const material of currentProduct.value.materials) {
      const materialInStock = materialList.value.find(m => m.name === material.name)
      if (!materialInStock) {
        alert(`材料 ${material.name} 不存在，无法完成销售`)
        return
      }
      
      const requiredQuantity = material.quantity * saleQuantity
      if (materialInStock.available < requiredQuantity) {
        alert(`材料 ${material.name} 库存不足，需要 ${requiredQuantity} 个，现有 ${materialInStock.available} 个`)
        return
      }
    }
  }
  
  // 减少产品库存
  const productIndex = productList.value.findIndex(p => p.id === currentProduct.value.id)
  if (productIndex > -1) {
    // 确保产品库存不为负值
    productList.value[productIndex].available = Math.max(0, productList.value[productIndex].available - saleQuantity)
    
    // 更新产品状态
    const product = productList.value[productIndex]
    if (product.available <= 0) {
      product.status = 'out-of-stock'
    } else if (product.available < 50) {
      product.status = 'insufficient'
    } else {
      product.status = 'available'
    }
  }
  
  // 减少对应材料的库存
  if (currentProduct.value.materials) {
    currentProduct.value.materials.forEach(material => {
      const materialIndex = materialList.value.findIndex(m => m.name === material.name)
      if (materialIndex > -1) {
        const totalUsed = material.quantity * saleQuantity
        // 确保材料库存不为负值
        materialList.value[materialIndex].available = Math.max(0, materialList.value[materialIndex].available - totalUsed)
        
        // 更新材料状态
        const mat = materialList.value[materialIndex]
        if (mat.available <= 0) {
          mat.status = 'out-of-stock'
        } else if (mat.available < 50) {
          mat.status = 'insufficient'
        } else {
          mat.status = 'available'
        }
      }
    })
  }
  
  // 重新计算所有产品产能
  recalculateProductCapacity()
  
  // 保存销售记录
  const newRecord = {
    id: Math.max(...salesRecords.value.map(s => s.id), 0) + 1,
    productId: newSale.value.productId,
    productName: newSale.value.productName,
    quantity: saleQuantity,
    date: newSale.value.date,
    timestamp: new Date().toLocaleString('zh-CN')
  }
  salesRecords.value.push(newRecord)
  
  // 提示成功
  hapticFeedback('success')
  alert(`成功销售 ${saleQuantity} 件 ${newSale.value.productName}！\n库存已更新，销售记录已保存。`)
  
  // 关闭弹窗
  closeSalesModal()
}

// 物流追踪相关方法
const generateSignature = (requestData) => {
  // 生成快递鸟API签名
  const crypto = window.crypto || window.msCrypto
  if (!crypto) {
    console.warn('浏览器不支持crypto API，使用模拟签名')
    return 'mock_signature'
  }
  
  // 这里应该使用MD5加密，但浏览器环境需要引入crypto-js库
  // 暂时返回模拟签名，实际项目中应该在后端处理
  return 'mock_signature_' + Date.now()
}



const trackExpressPackage = async (trackingNumber, expressCode, customerName = '') => {
  try {
    console.log(`🔍 通过后端查询快递: ${expressCode} - ${trackingNumber}`)
    
    // 调用后端API
    const response = await fetch(`${BACKEND_CONFIG.baseUrl}${BACKEND_CONFIG.endpoints.track}`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        trackingNumber,
        expressCode,
        customerName // 顺丰需要
      })
    })
    
    const result = await response.json()
    console.log('📋 后端API响应:', result)
    
    if (result.success && result.data) {
      const kdniaoData = result.data
      
      if (kdniaoData.Success && kdniaoData.Traces && kdniaoData.Traces.length > 0) {
        // 返回最新的物流信息
        const latestTrace = kdniaoData.Traces[kdniaoData.Traces.length - 1]
        return {
          success: true,
          data: {
            acceptTime: latestTrace.AcceptTime,
            acceptStation: latestTrace.AcceptStation,
            remark: latestTrace.Remark || '包裹运输中'
          }
        }
      } else {
        const reason = kdniaoData.Reason || '暂无轨迹信息'
        console.warn('❌ 快递鸟查询失败:', reason)
        return {
          success: false,
          error: reason
        }
      }
    } else {
      console.error('❌ 后端API调用失败:', result.error)
      return {
        success: false,
        error: result.error || '后端服务异常'
      }
    }
  } catch (error) {
    console.error('❌ 物流查询异常:', error)
    
    // 返回模拟数据
    return {
      success: true,
      data: {
        acceptTime: new Date().toLocaleString('zh-CN'),
        acceptStation: `${expressCode}物流中心`,
        remark: `快件运输中（后端服务异常，显示模拟数据）`
      }
    }
  }
}

const refreshLogisticsInfo = async (logistics) => {
  hapticFeedback('light')
  
  // 重新识别快递公司（确保使用最新的识别算法）
  const identifiedCompany = await identifyExpressCompany(logistics.trackingNumber)
  const expressCode = identifiedCompany.code
  const companyInfo = identifiedCompany.displayName
  
  // 更新物流记录中的公司信息
  const index = logisticsList.value.findIndex(item => item.id === logistics.id)
  if (index > -1) {
    logisticsList.value[index].company = identifiedCompany.company
    logisticsList.value[index].companyDisplayName = identifiedCompany.displayName
  }
  
  console.log(`🔄 通过后端刷新物流信息: ${companyInfo} (${expressCode}) - ${logistics.trackingNumber}`)
  
  const result = await trackExpressPackage(logistics.trackingNumber, expressCode)
  
  if (result.success) {
    // 更新物流信息
    if (index > -1) {
      logisticsList.value[index].latestTrace = result.data
      logisticsList.value[index].lastUpdate = new Date().toLocaleString('zh-CN')
      console.log('✅ 物流信息已更新:', result.data)
      
      // 成功提示
      if (result.data.remark.includes('模拟数据')) {
        alert(`⚠️ ${companyInfo}信息已更新\n注意：当前显示模拟数据\n原因：后端服务异常`)
      } else {
        alert(`✅ ${companyInfo}信息更新成功！\n最新状态: ${result.data.remark}`)
      }
    }
  } else {
    alert(`❌ ${companyInfo}查询失败\n原因: ${result.error}\n\n💡 提示：确保后端服务正常运行`)
  }
}

// 弹窗相关方法
const closeModal = () => {
  hapticFeedback('light')
  showAddProductModal.value = false
  // 重置表单
  resetForm()
}

const resetForm = () => {
  newProduct.value = {
    name: '',
    price: '',
    materials: [
      { name: '', quantity: 1 }
    ]
  }
}

const addMaterial = () => {
  hapticFeedback('light')
  newProduct.value.materials.push({ name: '', quantity: 1 })
}

const removeMaterial = (index) => {
  hapticFeedback('light')
  if (newProduct.value.materials.length > 1) {
    newProduct.value.materials.splice(index, 1)
  }
}

const saveProduct = () => {
  hapticFeedback('success')
  
  // 验证表单
  if (!newProduct.value.name.trim()) {
    alert('请输入商品名称')
    return
  }
  
  if (!newProduct.value.price || newProduct.value.price <= 0) {
    alert('请输入有效的商品售价')
    return
  }
  
  // 验证材料
  for (let material of newProduct.value.materials) {
    if (!material.name.trim()) {
      alert('请填写完整的材料信息')
      return
    }
    if (!material.quantity || material.quantity <= 0) {
      alert('请输入有效的材料数量')
      return
    }
  }
  
  // 处理材料数据 - 添加新材料到材料列表
  const processedMaterials = []
  for (let material of newProduct.value.materials) {
    const materialName = material.name.trim()
    const quantity = parseInt(material.quantity)
    
    // 检查材料是否已存在
    const existingMaterial = materialList.value.find(m => m.name === materialName)
    if (!existingMaterial) {
      // 添加新材料到材料列表
      const newMaterialId = Math.max(...materialList.value.map(m => m.id), 0) + 1
      const today = new Date()
      const dateStr = `${today.getFullYear()}-${String(today.getMonth() + 1).padStart(2, '0')}-${String(today.getDate()).padStart(2, '0')}`
      
             materialList.value.push({
         id: newMaterialId,
         name: materialName,
         available: 0, // 新材料初始库存为0
         lastImport: '', // 新材料没有进货记录
         status: 'insufficient' // 新材料状态为不足
       })
      
      console.log(`✅ 新材料 "${materialName}" 已添加到材料管理`)
    }
    
    processedMaterials.push({
      name: materialName,
      quantity: quantity
    })
  }
  
  // 创建商品描述
  const materialCount = processedMaterials.reduce((sum, m) => sum + m.quantity, 0)
  const description = `${materialCount}件材料组成`
  
  // 添加产品到产品列表
  const newProductId = Math.max(...productList.value.map(p => p.id), 0) + 1
  const newProductData = {
    id: newProductId,
    name: newProduct.value.name,
    description: description,
    available: 0, // 新产品初始库存为0
    status: 'insufficient', // 新产品状态为不足
    materials: processedMaterials,
    price: parseFloat(newProduct.value.price)
  }
  
  productList.value.push(newProductData)
  
  console.log('✅ 商品保存成功:', newProductData)
  
  // 关闭弹窗并重置表单
  closeModal()
  
  // 显示成功提示
  setTimeout(() => {
    alert(`商品"${newProduct.value.name}"添加成功！\n${processedMaterials.filter(m => !materialList.value.some(existing => existing.name === m.name && existing.id < newProductId)).length > 0 ? '新材料已自动添加到材料管理中。' : ''}`)
  }, 300)
}

// 采购弹窗相关方法
const closePurchaseModal = () => {
  hapticFeedback('light')
  showPurchaseModal.value = false
  // 重置表单
  resetPurchaseForm()
}

const resetPurchaseForm = () => {
  newPurchase.value = {
    trackingNumber: '',
    selectedMaterials: []
  }
}

const isMaterialSelected = (materialId) => {
  return newPurchase.value.selectedMaterials.some(item => item.materialId === materialId)
}

const getSelectedMaterial = (materialId) => {
  return newPurchase.value.selectedMaterials.find(item => item.materialId === materialId)
}

const toggleMaterialSelection = (material) => {
  hapticFeedback('light')
  
  const existingIndex = newPurchase.value.selectedMaterials.findIndex(
    item => item.materialId === material.id
  )
  
  if (existingIndex > -1) {
    // 取消选择
    newPurchase.value.selectedMaterials.splice(existingIndex, 1)
  } else {
    // 选择材料
    newPurchase.value.selectedMaterials.push({
      materialId: material.id,
      materialName: material.name,
      quantity: 1
    })
  }
}

const completePurchase = async () => {
  hapticFeedback('success')
  
  // 验证表单
  if (!newPurchase.value.trackingNumber.trim()) {
    alert('请输入物流单号')
    return
  }
  
  if (newPurchase.value.selectedMaterials.length === 0) {
    alert('请至少选择一种材料')
    return
  }
  
  // 验证数量
  for (let item of newPurchase.value.selectedMaterials) {
    if (!item.quantity || item.quantity <= 0) {
      alert('请输入有效的采购数量')
      return
    }
  }
  
  // 创建物流信息
  const materialItems = newPurchase.value.selectedMaterials.map(item => 
    `+${item.quantity}${item.materialName}`
  ).join(' ')
  
  // 智能识别快递公司
  const identifiedCompany = await identifyExpressCompany(newPurchase.value.trackingNumber)
  console.log('🔍 智能识别快递公司:', identifiedCompany)
  
  // 添加到物流列表
  const newLogisticsId = Math.max(...logisticsList.value.map(l => l.id), 0) + 1
  const newLogistics = {
    id: newLogisticsId,
    company: identifiedCompany.company,
    companyDisplayName: identifiedCompany.displayName,
    location: '材料采购中心',
    items: materialItems,
    trackingNumber: newPurchase.value.trackingNumber,
    status: '运输中',
    lastUpdate: new Date().toLocaleString('zh-CN'),
    latestTrace: {
      acceptTime: new Date().toLocaleString('zh-CN'),
      acceptStation: `${identifiedCompany.displayName}发货中心`,
      remark: `快件已由${identifiedCompany.displayName}揽收，正在运输中`
    },
    materials: newPurchase.value.selectedMaterials.map(item => ({
      name: item.materialName,
      quantity: parseInt(item.quantity)
    }))
  }
  
  logisticsList.value.push(newLogistics)
  
  console.log('✅ 采购订单创建成功:', {
    trackingNumber: newPurchase.value.trackingNumber,
    materials: newPurchase.value.selectedMaterials,
    logistics: newLogistics
  })
  
  // 关闭弹窗并重置表单
  closePurchaseModal()
  
  // 显示成功提示并自动刷新物流信息
  setTimeout(() => {
    alert(`采购订单创建成功！\n物流单号: ${newPurchase.value.trackingNumber}\n已添加到在途物流中跟踪。`)
    
    // 自动刷新新添加的物流信息
    setTimeout(() => {
      console.log('🔄 自动刷新新添加的物流信息...')
      refreshLogisticsInfo(newLogistics)
    }, 500)
  }, 300)
}

// 数据加载函数
const loadDataFromBackend = async () => {
  try {
    // 产品
    const prodRes = await apiFetch('/api/products')
    if (prodRes.ok) {
      productList.value = await prodRes.json()
    }
    // 材料库存
    const matRes = await apiFetch('/api/inventory')
    if (matRes.ok) {
      materialList.value = await matRes.json()
    }
    // 在途物流
    const logRes = await apiFetch('/api/purchase')
    if (logRes.ok) {
      logisticsList.value = await logRes.json()
    }
  } catch (e) {
    console.error('❌ 数据加载失败', e)
  }
}

onMounted(() => {
  console.log('🌸 Hello Kitty 材料管理系统已启动')
  loadDataFromBackend()
})

// 登录状态
const loggedIn = ref(localStorage.getItem('loggedIn') === 'true')
const loginForm = ref({ username: '', password: '' })

const showPwd = ref(false)

const handleLogin = async () => {
  try {
    const res = await apiFetch('/api/login', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(loginForm.value)
    })
    const data = await res.json()
    if (data.success) {
      loggedIn.value = true
      localStorage.setItem('loggedIn', 'true')
    } else {
      alert(data.error || '登录失败')
    }
  } catch (e) {
    alert('网络错误，登录失败')
  }
}

// after showPwd ref add svg strings
const eyeOff = `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-eye"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/></svg>`
const eyeOn = `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-eye-off"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/><line x1="4" y1="4" x2="20" y2="20"/></svg>`

const logoutSvg = `<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="lucide lucide-log-out"><path d="m16 17 5-5-5-5"/><path d="M21 12H9"/><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/></svg>`

const handleLogout = () => {
  localStorage.removeItem('loggedIn')
  loggedIn.value = false
}
</script>

<style scoped>
.app {
  min-height: 100vh;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 50%, #f1f3f4 100%);
  padding-top: env(safe-area-inset-top, 0);
  padding-bottom: env(safe-area-inset-bottom, 20px);
}

/* 头部样式 - 液态玻璃效果 */
.header {
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  color: #1d1d1f;
  padding: 10px 0px;
  position: relative;
  border-bottom: 1px solid rgba(0, 0, 0, 0.06);
}

.header-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  max-width: 470px;
  margin: 0 auto;
}

.title {
  font-size: 28px;
  font-weight: 700;
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', sans-serif;
  letter-spacing: -0.5px;
  background: linear-gradient(135deg, #1d1d1f 0%, #6e6e73 100%);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  display: inline-block;
}

.kitty-text {
  position: relative;
  display: inline-block;
  color: white;
  background: none;
  -webkit-background-clip: unset;
  -webkit-text-fill-color: white;
  padding: 4px 12px;
  border-radius: 16px;
  z-index: 2;
}

.kitty-background {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, #ff69b4 0%, #ff1493 50%, #ff69b4 100%);
  border-radius: 16px;
  z-index: -1;
}

.header-btn {
  background: rgba(255, 255, 255, 0.6);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  color: #1d1d1f;
  padding: 8px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.3s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  width: 40px;
  height: 40px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

.header-btn:hover {
  background: rgba(255, 255, 255, 0.8);
  transform: translateY(-1px);
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
}

.header-btn:active {
  transform: translateY(0);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}

/* 容器样式 - iOS风格 */
.container {
  width: 90%;
  max-width: 600px;
  margin: 0 auto;
  padding: 0;
}

/* 模块样式 - iOS风格 */
.section {
  margin-bottom: 10px;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  padding: 0 4px;
}

.section-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.section-btn {
  background: rgba(255, 182, 193, 0.15);
  border: 1px solid rgba(255, 182, 193, 0.3);
  border-radius: 12px;
  width: 40px;
  height: 40px;
  display: flex;
  margin-top: 15px;
  align-items: center;
  justify-content: center;
  color: #ff69b4;
  cursor: pointer;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.section-btn:hover {
  background: rgba(255, 182, 193, 0.25);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(255, 182, 193, 0.3);
}

.section-btn:active {
  transform: translateY(0);
}

.section-title {
  font-size: 24px;
  font-weight: 800;
  color: #1d1d1f;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', sans-serif;
  letter-spacing: -0.6px;
  margin-top: 20px;
}

.section-count {
  background: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  color: #1d1d1f;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 700;
  margin-top: 20px;
  min-width: 32px;
  text-align: center;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
  border: 1px solid rgba(255, 255, 255, 0.2);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
}

/* Neumorphism筛选标签样式 */
.radio-inputs {
  position: relative;
  display: flex;
  flex-wrap: wrap;
  border-radius: 1rem;
  background: linear-gradient(145deg, #e6e6e6, #ffffff);
  box-sizing: border-box;
  box-shadow:
    5px 5px 15px rgba(0, 0, 0, 0.15),
    -5px -5px 15px rgba(255, 255, 255, 0.8);
  padding: 0.5rem;
  width: 100%;
  max-width: 300px;
  margin: 0 0 24px 0;
  font-size: 14px;
  gap: 0.5rem;
}

.radio-inputs .radio {
  flex: 1 1 auto;
  text-align: center;
  position: relative;
}

.radio-inputs .radio input {
  display: none;
}

.radio-inputs .radio .name {
  display: flex;
  cursor: pointer;
  align-items: center;
  justify-content: center;
  border-radius: 0.7rem;
  border: none;
  padding: 0.7rem 0;
  color: #2d3748;
  font-weight: 500;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
  background: linear-gradient(145deg, #ffffff, #e6e6e6);
  box-shadow:
    3px 3px 6px rgba(0, 0, 0, 0.1),
    -3px -3px 6px rgba(255, 255, 255, 0.7);
  transition: all 0.2s ease;
  overflow: hidden;
  position: relative;
}

.radio-inputs .radio input:checked + .name {
  background: linear-gradient(145deg, #ff69b4, #ff1493);
  color: white;
  font-weight: 600;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.2);
  box-shadow:
    inset 2px 2px 5px rgba(0, 0, 0, 0.2),
    inset -2px -2px 5px rgba(255, 255, 255, 0.1),
    3px 3px 8px rgba(255, 105, 180, 0.3);
  transform: translateY(2px);
}

/* Hover effect */
.radio-inputs .radio:hover .name {
  background: linear-gradient(145deg, #f0f0f0, #ffffff);
  transform: translateY(-1px);
  box-shadow:
    4px 4px 8px rgba(0, 0, 0, 0.1),
    -4px -4px 8px rgba(255, 255, 255, 0.8);
}

.radio-inputs .radio:hover input:checked + .name {
  transform: translateY(1px);
}

/* Animation */
.radio-inputs .radio input:checked + .name {
  animation: select 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* Particles */
.radio-inputs .radio .name::before,
.radio-inputs .radio .name::after {
  content: "";
  position: absolute;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  opacity: 0;
  pointer-events: none;
}

.radio-inputs .radio input:checked + .name::before,
.radio-inputs .radio input:checked + .name::after {
  animation: particles 0.8s ease-out forwards;
}

.radio-inputs .radio .name::before {
  background: #ffb6c1;
  box-shadow: 0 0 6px #ffb6c1;
  top: -10px;
  left: 50%;
  transform: translateX(-50%);
}

.radio-inputs .radio .name::after {
  background: #ffc0cb;
  box-shadow: 0 0 8px #ffc0cb;
  bottom: -10px;
  left: 50%;
  transform: translateX(-50%);
}

/* Multiple particles */
.radio-inputs .radio input:checked + .name {
  overflow: visible;
}

.radio-inputs .radio input:checked + .name::before {
  box-shadow:
    0 0 6px #ffb6c1,
    10px -10px 0 #ffb6c1,
    -10px -10px 0 #ffb6c1;
  animation: multi-particles-top 0.8s ease-out forwards;
}

.radio-inputs .radio input:checked + .name::after {
  box-shadow:
    0 0 8px #ffc0cb,
    10px 10px 0 #ffc0cb,
    -10px 10px 0 #ffc0cb;
  animation: multi-particles-bottom 0.8s ease-out forwards;
}

/* 产品卡片样式 - iOS风格 */
.product-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.product-card {
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  color: #1d1d1f;
  padding: 20px;
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-height: 140px;
  aspect-ratio: 1 / 1.1;
  box-shadow: 0 8px 40px rgba(0, 0, 0, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.3);
  transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  position: relative;
  overflow: hidden;
}

.product-card::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -50%;
  width: 100%;
  height: 100%;
  background: linear-gradient(45deg, transparent 30%, rgba(255, 255, 255, 0.1) 50%, transparent 70%);
  transition: all 0.6s ease;
  opacity: 0;
}

.product-card:hover::before {
  animation: shimmer 1.5s ease-in-out;
}

.product-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 16px 60px rgba(0, 0, 0, 0.15);
  border-color: rgba(255, 255, 255, 0.4);
}

.product-card:active {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.product-info {
  flex: 1;
  position: relative;
  z-index: 2;
}

.product-name {
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 6px;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', sans-serif;
  letter-spacing: -0.3px;
  line-height: 1.2;
}

.product-desc {
  font-size: 12px;
  color: #6e6e73;
  line-height: 1.3;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
  font-weight: 500;
}

.availability-badge {
  align-self: flex-start;
  padding: 6px 12px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 700;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  position: relative;
  z-index: 2;
}

.availability-badge.available {
  background: rgba(52, 199, 89, 0.15);
  color: #34c759;
  border-color: rgba(52, 199, 89, 0.2);
}

.availability-badge.limited {
  background: rgba(255, 159, 10, 0.15);
  color: #ff9f0a;
  border-color: rgba(255, 159, 10, 0.2);
}

.availability-text {
  font-size: 11px;
  font-weight: 600;
}

.availability-count {
  font-weight: 800;
  font-size: 12px;
}

/* 材料卡片样式 - iOS风格 */
.material-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.material-card {
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  color: #1d1d1f;
  padding: 20px;
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-height: 140px;
  aspect-ratio: 1 / 1.1;
  box-shadow: 0 8px 40px rgba(0, 0, 0, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.3);
  transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  position: relative;
  overflow: hidden;
}

.material-card::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -50%;
  width: 100%;
  height: 100%;
  background: linear-gradient(45deg, transparent 30%, rgba(255, 255, 255, 0.1) 50%, transparent 70%);
  transition: all 0.6s ease;
  opacity: 0;
}

.material-card:hover::before {
  animation: shimmer 1.5s ease-in-out;
}

.material-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 16px 60px rgba(0, 0, 0, 0.15);
  border-color: rgba(255, 255, 255, 0.4);
}

.material-card:active {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.material-info {
  flex: 1;
  position: relative;
  z-index: 2;
}

.material-name {
  font-size: 16px;
  font-weight: 700;
  margin-bottom: 6px;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', sans-serif;
  letter-spacing: -0.3px;
  line-height: 1.2;
}

.material-date {
  font-size: 12px;
  color: #6e6e73;
  line-height: 1.3;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
  font-weight: 500;
}

.material-stock {
  align-self: flex-start;
  padding: 6px 12px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 700;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  position: relative;
  z-index: 2;
}

.material-stock.good {
  background: rgba(52, 199, 89, 0.15);
  color: #34c759;
  border-color: rgba(52, 199, 89, 0.2);
}

.material-stock.warning {
  background: rgba(255, 159, 10, 0.15);
  color: #ff9f0a;
  border-color: rgba(255, 159, 10, 0.2);
}

.stock-text {
  font-size: 11px;
  font-weight: 600;
}

.stock-count {
  font-weight: 800;
  font-size: 12px;
}

/* 物流列表样式 - 液态玻璃效果 */
.logistics-list {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}

.logistics-item {
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  padding: 20px;
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  box-shadow: 0 8px 40px rgba(0, 0, 0, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.3);
  transition: all 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94);
  position: relative;
  overflow: hidden;
}

.logistics-item::before {
  content: '';
  position: absolute;
  top: -50%;
  right: -50%;
  width: 100%;
  height: 100%;
  background: linear-gradient(45deg, transparent 30%, rgba(255, 255, 255, 0.1) 50%, transparent 70%);
  transition: all 0.6s ease;
  opacity: 0;
}

.logistics-item:hover::before {
  animation: shimmer 1.5s ease-in-out;
}

.logistics-item:hover {
  transform: translateY(-4px);
  box-shadow: 0 16px 60px rgba(0, 0, 0, 0.15);
  border-color: rgba(255, 255, 255, 0.4);
}

.logistics-item:active {
  transform: translateY(-2px);
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
}

.logistics-icon {
  width: 50px;
  height: 50px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.2);
  position: relative;
  z-index: 2;
  background: rgba(255, 255, 255, 0.9);
  overflow: hidden;
}

.logistics-logo {
  width: 32px;
  height: 32px;
  object-fit: contain;
  transition: all 0.3s ease;
}

.logistics-icon:hover .logistics-logo {
  transform: scale(1.1);
}

/* 新的布局样式 */
.logistics-header {
  display: flex;
  align-items: center;
  gap: 16px;
  width: 100%;
}

.logistics-title-container {
  flex: 1;
  display: flex;
  align-items: center;
}

  .logistics-details {
    display: flex;
    align-items: flex-start;
    gap: 16px;
    position: relative;
  }

  .tracking-content {
    display: flex;
    align-items: flex-start;
    gap: 12px;
    width: 100%;
  }

  .tracking-info {
    flex: 1;
  }

.logistics-info {
  flex: 1;
  position: relative;
  z-index: 2;
}

.logistics-title {
  font-size: 16px;
  font-weight: 700;
  color: #1d1d1f;
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', sans-serif;
  letter-spacing: -0.3px;
  line-height: 1.2;
}

.logistics-desc {
  font-size: 14px;
  color: #6e6e73;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
  font-weight: 500;
  line-height: 1.3;
  margin-left: 10px;
}

.logistics-tracking {
  margin-top: 12px;
  padding: 12px;
  background: rgba(0, 0, 0, 0.02);
  border-radius: 8px;
  border: 1px solid rgba(0, 0, 0, 0.05);
}

.tracking-time {
  font-size: 12px;
  color: #ff69b4;
  font-weight: 600;
  margin: 0 0 4px 0;
}

.tracking-station {
  font-size: 13px;
  color: #1c1c1e;
  font-weight: 500;
  margin: 0 0 4px 0;
}

.tracking-remark {
  font-size: 12px;
  color: #8e8e93;
  margin: 0;
  line-height: 1.4;
}

.refresh-btn {
  background: rgba(255, 182, 193, 0.15);
  border: 1px solid rgba(255, 182, 193, 0.3);
  border-radius: 8px;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ff69b4;
  cursor: pointer;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.refresh-btn:hover {
  background: rgba(255, 182, 193, 0.25);
  transform: rotate(180deg);
}

.refresh-btn:active {
  transform: rotate(180deg) scale(0.95);
}

.receive-btn.uiverse {
  --duration: 7s;
  --easing: linear;
  --c-color-1: rgba(255, 182, 193, 0.8);
  --c-color-2: #ff69b4;
  --c-color-3: #ff1493;
  --c-color-4: rgba(255, 192, 203, 0.9);
  --c-shadow: rgba(255, 105, 180, 0.6);
  --c-shadow-inset-top: rgba(255, 182, 193, 0.9);
  --c-shadow-inset-bottom: rgba(255, 240, 245, 0.8);
  --c-radial-inner: #ff69b4;
  --c-radial-outer: #ffb6c1;
  --c-color: #fff;
  -webkit-tap-highlight-color: transparent;
  -webkit-appearance: none;
  outline: none;
  position: relative;
  cursor: pointer;
  border: none;
  display: table;
  border-radius: 20px;
  padding: 0;
  margin: 0;
  text-align: center;
  font-weight: 600;
  font-size: 14px;
  letter-spacing: 0.02em;
  line-height: 1.5;
  color: var(--c-color);
  background: radial-gradient(
    circle,
    var(--c-radial-inner),
    var(--c-radial-outer) 80%
  );
  box-shadow: 0 0 14px var(--c-shadow);
  flex-shrink: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
  z-index: 2;
}

.receive-btn.uiverse:before {
  content: "";
  pointer-events: none;
  position: absolute;
  z-index: 3;
  left: 0;
  top: 0;
  right: 0;
  bottom: 0;
  border-radius: 20px;
  box-shadow:
    inset 0 3px 12px var(--c-shadow-inset-top),
    inset 0 -3px 4px var(--c-shadow-inset-bottom);
}

.receive-btn.uiverse .wrapper {
  -webkit-mask-image: -webkit-radial-gradient(white, black);
  overflow: hidden;
  border-radius: 20px;
  min-width: 80px;
  padding: 10px 16px;
}

.receive-btn.uiverse .wrapper span {
  display: inline-block;
  position: relative;
  z-index: 1;
}

.receive-btn.uiverse:hover {
  --duration: 1400ms;
  transform: translateY(-2px);
}

.receive-btn.uiverse:active {
  transform: translateY(0);
}

.receive-btn.uiverse .wrapper .circle {
  position: absolute;
  left: 0;
  top: 0;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  filter: blur(var(--blur, 6px));
  background: var(--background, transparent);
  transform: translate(var(--x, 0), var(--y, 0)) translateZ(0);
  animation: var(--animation, none) var(--duration) var(--easing) infinite;
}

.receive-btn.uiverse .wrapper .circle.circle-1,
.receive-btn.uiverse .wrapper .circle.circle-9,
.receive-btn.uiverse .wrapper .circle.circle-10 {
  --background: var(--c-color-4);
}

.receive-btn.uiverse .wrapper .circle.circle-3,
.receive-btn.uiverse .wrapper .circle.circle-4 {
  --background: var(--c-color-2);
  --blur: 10px;
}

.receive-btn.uiverse .wrapper .circle.circle-5,
.receive-btn.uiverse .wrapper .circle.circle-6 {
  --background: var(--c-color-3);
  --blur: 12px;
}

.receive-btn.uiverse .wrapper .circle.circle-2,
.receive-btn.uiverse .wrapper .circle.circle-7,
.receive-btn.uiverse .wrapper .circle.circle-8,
.receive-btn.uiverse .wrapper .circle.circle-11,
.receive-btn.uiverse .wrapper .circle.circle-12 {
  --background: var(--c-color-1);
  --blur: 8px;
}

.receive-btn.uiverse .wrapper .circle.circle-1 {
  --x: 0;
  --y: -30px;
  --animation: circle-1;
}

.receive-btn.uiverse .wrapper .circle.circle-2 {
  --x: 70px;
  --y: 6px;
  --animation: circle-2;
}

.receive-btn.uiverse .wrapper .circle.circle-3 {
  --x: -10px;
  --y: -10px;
  --animation: circle-3;
}

.receive-btn.uiverse .wrapper .circle.circle-4 {
  --x: 60px;
  --y: -10px;
  --animation: circle-4;
}

.receive-btn.uiverse .wrapper .circle.circle-5 {
  --x: 10px;
  --y: -3px;
  --animation: circle-5;
}

.receive-btn.uiverse .wrapper .circle.circle-6 {
  --x: 42px;
  --y: 12px;
  --animation: circle-6;
}

.receive-btn.uiverse .wrapper .circle.circle-7 {
  --x: 6px;
  --y: 21px;
  --animation: circle-7;
}

.receive-btn.uiverse .wrapper .circle.circle-8 {
  --x: 21px;
  --y: -3px;
  --animation: circle-8;
}

.receive-btn.uiverse .wrapper .circle.circle-9 {
  --x: 15px;
  --y: -9px;
  --animation: circle-9;
}

.receive-btn.uiverse .wrapper .circle.circle-10 {
  --x: 48px;
  --y: 12px;
  --animation: circle-10;
}

.receive-btn.uiverse .wrapper .circle.circle-11 {
  --x: 3px;
  --y: 3px;
  --animation: circle-11;
}

.receive-btn.uiverse .wrapper .circle.circle-12 {
  --blur: 10px;
  --x: 39px;
  --y: 3px;
  --animation: circle-12;
}

/* iOS响应式优化 */
@media (max-width: 480px) {
  .container {
    width: 95%;
  }
  
  .product-grid,
  .material-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
  }
  
  .header {
    padding: 20px 16px;
  }
  
  .title {
    font-size: 28px;
  }
  
  .header-btn {
    width: 36px;
    height: 36px;
  }
  
  .section-title {
    font-size: 24px;
  }
}

@media (max-width: 360px) {
  .container {
    width: 95%;
  }
  
  .product-grid,
  .material-grid {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  .header {
    padding: 20px 12px;
  }
  
  .title {
    font-size: 24px;
  }
  
  .header-btn {
    width: 32px;
    height: 32px;
  }
  
  .header-btn svg {
    width: 20px;
    height: 20px;
  }
  
  .section-title {
    font-size: 22px;
  }
  
  .radio-inputs {
    max-width: 280px;
    padding: 0.4rem;
    gap: 0.4rem;
    margin: 0 0 20px 0;
  }
  
  .radio-inputs .radio .name {
    padding: 0.6rem 0;
    font-size: 13px;
  }
  
  .logistics-icon {
    width: 45px;
    height: 45px;
  }
  
  .logistics-logo {
    width: 28px;
    height: 28px;
  }
}

/* iOS安全区域支持 */
@supports (padding-bottom: env(safe-area-inset-bottom)) {
  .app {
    padding-bottom: calc(20px + env(safe-area-inset-bottom));
  }
}

/* iOS震动反馈（需要JavaScript配合） */
@media (hover: none) and (pointer: coarse) {
  .product-card:active,
  .material-card:active,
  .receive-btn:active,
  .filter-tab:active {
    transition: transform 0.1s ease;
  }
}

/* 动画效果 */
@keyframes shimmer {
  0% {
    opacity: 0;
    transform: translateX(-100%) translateY(-100%) rotate(45deg);
  }
  50% {
    opacity: 1;
  }
  100% {
    opacity: 0;
    transform: translateX(100%) translateY(100%) rotate(45deg);
  }
}

@keyframes float {
  0%, 100% {
    transform: translateY(0);
  }
  50% {
    transform: translateY(-2px);
  }
}

/* Neumorphism动画 */
@keyframes select {
  0% {
    transform: scale(0.95) translateY(2px);
  }
  50% {
    transform: scale(1.05) translateY(-1px);
  }
  100% {
    transform: scale(1) translateY(2px);
  }
}

@keyframes multi-particles-top {
  0% {
    opacity: 1;
    transform: translateX(-50%) translateY(0) scale(1);
  }
  40% {
    opacity: 0.8;
  }
  100% {
    opacity: 0;
    transform: translateX(-50%) translateY(-20px) scale(0);
    box-shadow:
      0 0 6px transparent,
      20px -20px 0 transparent,
      -20px -20px 0 transparent;
  }
}

@keyframes multi-particles-bottom {
  0% {
    opacity: 1;
    transform: translateX(-50%) translateY(0) scale(1);
  }
  40% {
    opacity: 0.8;
  }
  100% {
    opacity: 0;
    transform: translateX(-50%) translateY(20px) scale(0);
    box-shadow:
      0 0 8px transparent,
      20px 20px 0 transparent,
      -20px 20px 0 transparent;
  }
}

@keyframes particles {
  0% {
    opacity: 1;
    transform: translateX(-50%) translateY(0) scale(1);
  }
  40% {
    opacity: 0.8;
  }
  100% {
    opacity: 0;
    transform: translateX(-50%) translateY(-15px) scale(0);
  }
}

/* 收货按钮动画关键帧 */
@keyframes circle-1 {
  33% {
    transform: translate(0px, 12px) translateZ(0);
  }
  66% {
    transform: translate(9px, 48px) translateZ(0);
  }
}

@keyframes circle-2 {
  33% {
    transform: translate(60px, -8px) translateZ(0);
  }
  66% {
    transform: translate(54px, -36px) translateZ(0);
  }
}

@keyframes circle-3 {
  33% {
    transform: translate(15px, 9px) translateZ(0);
  }
  66% {
    transform: translate(9px, 3px) translateZ(0);
  }
}

@keyframes circle-4 {
  33% {
    transform: translate(57px, -9px) translateZ(0);
  }
  66% {
    transform: translate(84px, -6px) translateZ(0);
  }
}

@keyframes circle-5 {
  33% {
    transform: translate(63px, 21px) translateZ(0);
  }
  66% {
    transform: translate(30px, -24px) translateZ(0);
  }
}

@keyframes circle-6 {
  33% {
    transform: translate(21px, -12px) translateZ(0);
  }
  66% {
    transform: translate(57px, -42px) translateZ(0);
  }
}

@keyframes circle-7 {
  33% {
    transform: translate(6px, 21px) translateZ(0);
  }
  66% {
    transform: translate(15px, -45px) translateZ(0);
  }
}

@keyframes circle-8 {
  33% {
    transform: translate(24px, -3px) translateZ(0);
  }
  66% {
    transform: translate(42px, -15px) translateZ(0);
  }
}

@keyframes circle-9 {
  33% {
    transform: translate(15px, -9px) translateZ(0);
  }
  66% {
    transform: translate(60px, -6px) translateZ(0);
  }
}

@keyframes circle-10 {
  33% {
    transform: translate(51px, 15px) translateZ(0);
  }
  66% {
    transform: translate(75px, 21px) translateZ(0);
  }
}

@keyframes circle-11 {
  33% {
    transform: translate(3px, 3px) translateZ(0);
  }
  66% {
    transform: translate(51px, 15px) translateZ(0);
  }
}

@keyframes circle-12 {
  33% {
    transform: translate(42px, 0px) translateZ(0);
  }
  66% {
    transform: translate(45px, -24px) translateZ(0);
  }
}

/* 黑暗模式支持 */
@media (prefers-color-scheme: dark) {
  .app {
    background: linear-gradient(135deg, #1c1c1e 0%, #2c2c2e 50%, #1c1c1e 100%);
  }
  
  .header {
    background: rgba(44, 44, 46, 0.8);
    border-bottom-color: rgba(255, 255, 255, 0.1);
  }
  
  .title {
    background: linear-gradient(135deg, #ffffff 0%, #a1a1a6 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
  }
  
  .kitty-text {
    color: white;
    -webkit-text-fill-color: white;
  }
  
  .kitty-background {
    background: linear-gradient(135deg, #ff69b4 0%, #ff1493 50%, #ff69b4 100%);
  }
  
  .section-title {
    color: #ffffff;
  }
  
  .radio-inputs {
    background: linear-gradient(145deg, #2c2c2e, #1c1c1e);
    box-shadow:
      5px 5px 15px rgba(0, 0, 0, 0.3),
      -5px -5px 15px rgba(255, 255, 255, 0.02);
  }
  
  .radio-inputs .radio .name {
    background: linear-gradient(145deg, #1c1c1e, #2c2c2e);
    color: #8e8e93;
    box-shadow:
      3px 3px 6px rgba(0, 0, 0, 0.3),
      -3px -3px 6px rgba(255, 255, 255, 0.02);
  }
  
  .radio-inputs .radio input:checked + .name {
    background: linear-gradient(145deg, #0a84ff, #007aff);
    color: white;
  }
  
  .radio-inputs .radio:hover .name {
    background: linear-gradient(145deg, #2c2c2e, #3a3a3c);
    color: #ffffff;
  }
  
  .product-card,
  .material-card {
    background: rgba(44, 44, 46, 0.8);
    border-color: rgba(255, 255, 255, 0.1);
    color: #ffffff;
  }
  
  .logistics-item {
    background: rgba(44, 44, 46, 0.8);
    border-color: rgba(255, 255, 255, 0.1);
  }
  
  .logistics-title {
    color: #ffffff;
  }
  
  .logistics-desc {
    color: #8e8e93;
  }
  
  .logistics-tracking {
    background: rgba(255, 255, 255, 0.05);
    border-color: rgba(255, 255, 255, 0.1);
  }
  
  .tracking-time {
    color: #ff69b4;
  }
  
  .tracking-station {
    color: #ffffff;
  }
  
  .tracking-remark {
    color: #8e8e93;
  }
  
  .refresh-btn {
    background: rgba(255, 182, 193, 0.2);
    border-color: rgba(255, 182, 193, 0.35);
    color: #ffb6c1;
  }
  
  .refresh-btn:hover {
    background: rgba(255, 182, 193, 0.3);
  }
  
  .section-btn {
    background: rgba(255, 182, 193, 0.2);
    border-color: rgba(255, 182, 193, 0.35);
    color: #ffb6c1;
  }
  
  .section-btn:hover {
    background: rgba(255, 182, 193, 0.3);
    box-shadow: 0 4px 12px rgba(255, 182, 193, 0.25);
  }
  
  .receive-btn.uiverse {
    --c-shadow: rgba(255, 105, 180, 0.8);
    --c-shadow-inset-top: rgba(255, 182, 193, 0.95);
    --c-shadow-inset-bottom: rgba(255, 240, 245, 0.9);
  }
}

/* 添加商品弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.4);
  backdrop-filter: blur(10px);
  display: flex;
  align-items: flex-end;
  justify-content: center;
  z-index: 1000;
  animation: modalFadeIn 0.3s ease-out;
}

.modal-content {
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  border-radius: 24px 24px 0 0;
  width: 100%;
  max-width: 600px;
  max-height: 90vh;
  overflow-y: auto;
  box-shadow: 
    0 -10px 40px rgba(0, 0, 0, 0.15),
    0 0 0 1px rgba(255, 255, 255, 0.2);
  animation: modalSlideUp 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  position: relative;
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px 16px;
  border-bottom: 1px solid rgba(0, 0, 0, 0.08);
  position: sticky;
  top: 0;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(20px);
  z-index: 10;
}

.modal-close-btn {
  background: rgba(0, 0, 0, 0.06);
  border: none;
  border-radius: 50%;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #666;
  cursor: pointer;
  transition: all 0.2s ease;
}

.modal-close-btn:hover {
  background: rgba(0, 0, 0, 0.1);
  transform: scale(1.05);
}

.modal-close-btn:active {
  transform: scale(0.95);
}

.modal-title {
  font-family: "SF Pro Display", -apple-system, BlinkMacSystemFont, sans-serif;
  font-size: 20px;
  font-weight: 600;
  color: #1c1c1e;
  margin: 0;
  letter-spacing: -0.02em;
}

.modal-save-btn {
  background: linear-gradient(135deg, #ff69b4 0%, #ff1493 100%);
  border: none;
  border-radius: 16px;
  padding: 8px 16px;
  color: white;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: 0 2px 8px rgba(255, 105, 180, 0.3);
}

.modal-save-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(255, 105, 180, 0.4);
}

.modal-save-btn:active {
  transform: translateY(0);
}

.modal-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 24px;
}

.form-label {
  display: block;
  font-family: "SF Pro Text", -apple-system, BlinkMacSystemFont, sans-serif;
  font-size: 16px;
  font-weight: 600;
  color: #1c1c1e;
  margin-bottom: 8px;
  letter-spacing: -0.01em;
}

.form-input {
  width: 100%;
  padding: 16px 20px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 16px;
  font-size: 16px;
  font-family: "SF Pro Text", -apple-system, BlinkMacSystemFont, sans-serif;
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(10px);
  transition: all 0.2s ease;
  box-sizing: border-box;
}

.form-input:focus {
  outline: none;
  border-color: #007aff;
  box-shadow: 
    0 0 0 3px rgba(0, 122, 255, 0.1),
    0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-1px);
}

.form-input::placeholder {
  color: #8e8e93;
}

.materials-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
}

.add-material-btn {
  background: rgba(255, 182, 193, 0.15);
  border: 1px solid rgba(255, 182, 193, 0.3);
  border-radius: 12px;
  padding: 8px 12px;
  color: #ff69b4;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.2s ease;
}

.add-material-btn:hover {
  background: rgba(255, 182, 193, 0.25);
  transform: translateY(-1px);
}

.add-material-btn:active {
  transform: translateY(0);
}

.materials-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.material-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid rgba(0, 0, 0, 0.06);
  border-radius: 16px;
  transition: all 0.2s ease;
}

.material-item:hover {
  background: rgba(255, 255, 255, 0.8);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.material-inputs {
  display: flex;
  gap: 12px;
  flex: 1;
}

.material-name-input {
  flex: 2;
  margin-bottom: 0;
}

.material-quantity-input {
  flex: 1;
  margin-bottom: 0;
}

.remove-material-btn {
  background: rgba(255, 59, 48, 0.1);
  border: 1px solid rgba(255, 59, 48, 0.2);
  border-radius: 8px;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #ff3b30;
  cursor: pointer;
  transition: all 0.2s ease;
  flex-shrink: 0;
}

.remove-material-btn:hover {
  background: rgba(255, 59, 48, 0.15);
  transform: scale(1.05);
}

.remove-material-btn:active {
  transform: scale(0.95);
}

/* 弹窗动画 */
@keyframes modalFadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

@keyframes modalSlideUp {
  from {
    transform: translateY(100%);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

/* 暗色模式支持 */
@media (prefers-color-scheme: dark) {
  .modal-overlay {
    background: rgba(0, 0, 0, 0.6);
  }
  
  .modal-content {
    background: rgba(28, 28, 30, 0.95);
    box-shadow: 
      0 -10px 40px rgba(0, 0, 0, 0.5),
      0 0 0 1px rgba(255, 255, 255, 0.1);
  }
  
  .modal-header {
    background: rgba(28, 28, 30, 0.95);
    border-bottom-color: rgba(255, 255, 255, 0.1);
  }
  
  .modal-title {
    color: #ffffff;
  }
  
  .modal-close-btn {
    background: rgba(255, 255, 255, 0.1);
    color: #ffffff;
  }
  
  .modal-close-btn:hover {
    background: rgba(255, 255, 255, 0.15);
  }
  
  .form-label {
    color: #ffffff;
  }
  
  .form-input {
    background: rgba(58, 58, 60, 0.8);
    border-color: rgba(255, 255, 255, 0.1);
    color: #ffffff;
  }
  
  .form-input::placeholder {
    color: #8e8e93;
  }
  
  .material-item {
    background: rgba(58, 58, 60, 0.6);
    border-color: rgba(255, 255, 255, 0.1);
  }
  
  .material-item:hover {
    background: rgba(58, 58, 60, 0.8);
  }
}

/* 响应式调整 */
@media (max-width: 480px) {
  .modal-header {
    padding: 16px 20px 12px;
  }
  
  .modal-title {
    font-size: 18px;
  }
  
  .modal-body {
    padding: 20px;
  }
  
  .material-inputs {
    flex-direction: column;
    gap: 8px;
  }
  
  .material-name-input,
  .material-quantity-input {
    flex: none;
  }
}

/* 空状态样式 */
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;
}

.empty-gif {
  width: 120px;
  height: 120px;
  object-fit: contain;
  margin-bottom: 16px;
  border-radius: 16px;
  opacity: 0.8;
}

.empty-text {
  font-size: 16px;
  color: #8e8e93;
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
  font-weight: 500;
}

/* 暗色模式下的空状态 */
@media (prefers-color-scheme: dark) {
  .empty-text {
    color: #8e8e93;
  }
  
  .empty-gif {
    opacity: 0.7;
  }
}

/* 响应式调整 */
@media (max-width: 480px) {
  .empty-state {
    padding: 40px 20px;
  }
  
  .empty-gif {
    width: 100px;
    height: 100px;
  }
  
  .empty-text {
    font-size: 14px;
  }
}

/* 材料采购弹窗样式 */
.purchase-modal {
  max-height: 85vh;
}

.materials-selection {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 400px;
  overflow-y: auto;
  padding: 4px;
}

.material-selection-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px;
  background: rgba(255, 255, 255, 0.6);
  border: 1px solid rgba(0, 0, 0, 0.06);
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.2s ease;
  position: relative;
}

.material-selection-item:hover {
  background: rgba(255, 255, 255, 0.8);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.material-selection-item.selected {
  background: rgba(255, 182, 193, 0.2);
  border-color: rgba(255, 105, 180, 0.3);
  box-shadow: 0 0 0 2px rgba(255, 105, 180, 0.1);
}

.material-selection-info {
  flex: 1;
}

.material-selection-name {
  font-size: 16px;
  font-weight: 600;
  color: #1c1c1e;
  margin: 0 0 4px 0;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
}

.material-selection-stock {
  font-size: 14px;
  color: #8e8e93;
  margin: 0;
}

.material-selection-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 16px;
}

.quantity-label {
  font-size: 14px;
  font-weight: 500;
  color: #1c1c1e;
  white-space: nowrap;
}

.quantity-input {
  width: 80px;
  padding: 8px 12px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 8px;
  font-size: 14px;
  text-align: center;
  background: rgba(255, 255, 255, 0.8);
  transition: all 0.2s ease;
}

.quantity-input:focus {
  outline: none;
  border-color: #ff69b4;
  box-shadow: 0 0 0 2px rgba(255, 105, 180, 0.1);
}

.material-selection-checkbox {
  display: flex;
  align-items: center;
  flex-shrink: 0;
}

.checkbox {
  width: 24px;
  height: 24px;
  border: 2px solid rgba(0, 0, 0, 0.2);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(255, 255, 255, 0.8);
  transition: all 0.2s ease;
}

.checkbox.checked {
  background: #ff69b4;
  border-color: #ff69b4;
  color: white;
}

.checkbox:hover {
  border-color: #ff69b4;
}

/* 暗色模式支持 */
@media (prefers-color-scheme: dark) {
  .material-selection-item {
    background: rgba(58, 58, 60, 0.6);
    border-color: rgba(255, 255, 255, 0.1);
  }
  
  .material-selection-item:hover {
    background: rgba(58, 58, 60, 0.8);
  }
  
  .material-selection-item.selected {
    background: rgba(255, 105, 180, 0.15);
    border-color: rgba(255, 105, 180, 0.4);
  }
  
  .material-selection-name {
    color: #ffffff;
  }
  
  .material-selection-stock {
    color: #8e8e93;
  }
  
  .quantity-label {
    color: #ffffff;
  }
  
  .quantity-input {
    background: rgba(58, 58, 60, 0.8);
    border-color: rgba(255, 255, 255, 0.1);
    color: #ffffff;
  }
  
  .checkbox {
    background: rgba(58, 58, 60, 0.8);
    border-color: rgba(255, 255, 255, 0.2);
  }
  
  .checkbox.checked {
    background: #ff69b4;
    border-color: #ff69b4;
  }
}

/* 响应式调整 */
@media (max-width: 480px) {
  .material-selection-item {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
  
  .material-selection-controls {
    justify-content: center;
    margin: 0;
  }
  
  .material-selection-checkbox {
    align-self: center;
  }
  
  .materials-selection {
    max-height: 300px;
  }
  
  /* 物流卡片移动端优化 */
  .logistics-header {
    gap: 12px;
  }
  
  .logistics-icon {
    width: 40px;
    height: 40px;
  }
  
  .logistics-logo {
    width: 24px;
    height: 24px;
  }
  
  .logistics-title {
    font-size: 14px;
  }
  
  .logistics-details {
    gap: 12px;
  }
  
  .refresh-btn {
    width: 28px;
    height: 28px;
  }
  
  .tracking-content {
    gap: 8px;
  }
}

/* 销售弹窗样式 */
.sales-modal {
  max-width: 480px;
}

.product-preview {
  background: rgba(255, 182, 193, 0.1);
  border: 1px solid rgba(255, 182, 193, 0.2);
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 24px;
}

.product-preview-name {
  font-size: 18px;
  font-weight: 700;
  color: #1d1d1f;
  margin: 0 0 8px 0;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', sans-serif;
}

.product-preview-desc {
  font-size: 14px;
  color: #6e6e73;
  margin: 0 0 12px 0;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
}

.product-preview-stock {
  font-size: 14px;
  color: #6e6e73;
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Text', sans-serif;
}

.product-preview-stock .stock-count {
  font-weight: 600;
  color: #ff69b4;
}

.sales-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.quantity-control {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 8px;
}

.quantity-btn {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  border: 1px solid rgba(255, 182, 193, 0.3);
  background: rgba(255, 182, 193, 0.15);
  color: #ff69b4;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
}

.quantity-btn:hover {
  background: rgba(255, 182, 193, 0.25);
  transform: scale(1.05);
}

.quantity-btn:active {
  transform: scale(0.95);
}

.quantity-input {
  flex: 1;
  max-width: 80px;
  padding: 8px 12px;
  border: 1px solid rgba(255, 182, 193, 0.3);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.8);
  font-size: 16px;
  text-align: center;
  font-weight: 600;
  color: #1d1d1f;
  transition: all 0.2s ease;
}

.quantity-input:focus {
  outline: none;
  border-color: #ff69b4;
  box-shadow: 0 0 0 3px rgba(255, 105, 180, 0.1);
}

.material-consumption {
  background: rgba(255, 255, 255, 0.5);
  border: 1px solid rgba(255, 255, 255, 0.3);
  border-radius: 12px;
  padding: 16px;
}

.consumption-title {
  font-size: 14px;
  font-weight: 600;
  color: #6e6e73;
  margin: 0 0 12px 0;
  font-family: -apple-system, BlinkMacSystemFont, 'SF Pro Display', sans-serif;
}

.consumption-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.consumption-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid rgba(255, 182, 193, 0.2);
}

.consumption-item:last-child {
  border-bottom: none;
}

.consumption-material {
  font-size: 14px;
  color: #1d1d1f;
  font-weight: 500;
}

.consumption-amount {
  font-size: 14px;
  color: #ff69b4;
  font-weight: 600;
}

/* 深色模式销售弹窗 */
@media (prefers-color-scheme: dark) {
  .product-preview {
    background: rgba(255, 182, 193, 0.08);
    border-color: rgba(255, 182, 193, 0.15);
  }
  
  .product-preview-name {
    color: #f5f5f7;
  }
  
  .product-preview-desc,
  .product-preview-stock {
    color: #a1a1a6;
  }
  
  .quantity-btn {
    background: rgba(255, 182, 193, 0.1);
    border-color: rgba(255, 182, 193, 0.2);
  }
  
  .quantity-btn:hover {
    background: rgba(255, 182, 193, 0.2);
  }
  
  .quantity-input {
    background: rgba(255, 255, 255, 0.05);
    border-color: rgba(255, 182, 193, 0.2);
    color: #f5f5f7;
  }
  
  .material-consumption {
    background: rgba(255, 255, 255, 0.03);
    border-color: rgba(255, 255, 255, 0.1);
  }
  
  .consumption-title {
    color: #a1a1a6;
  }
  
  .consumption-material {
    color: #f5f5f7;
  }
  
  .consumption-item {
    border-bottom-color: rgba(255, 182, 193, 0.1);
  }
}

/* 登录页面样式 */
.login-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 50%, #f1f3f4 100%);
}

.login-title {
  font-size: 24px;
  font-weight: 700;
  color: #1d1d1f;
  margin-bottom: 24px;
}

.login-form {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  padding: 24px;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 16px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  width: 80%;
  max-width: 360px;
}

.login-input {
  width: 100%;
  padding: 12px 20px;
  border: 1px solid rgba(0, 0, 0, 0.1);
  border-radius: 8px;
  font-size: 16px;
  font-family: "SF Pro Text", -apple-system, BlinkMacSystemFont, sans-serif;
  background: rgba(255, 255, 255, 0.8);
  backdrop-filter: blur(10px);
  transition: all 0.2s ease;
  box-sizing: border-box;
}

.login-input:focus {
  outline: none;
  border-color: #ff69b4;
  box-shadow: 
    0 0 0 3px #f09bdb1a,
    0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-1px);
}

.login-btn {
  background: linear-gradient(135deg, #ff69b4 0%, #ff1493 100%);
  border: none;
  border-radius: 16px;
  padding: 12px 24px;
  color: white;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s ease;
  box-shadow: 0 2px 8px rgba(255, 105, 180, 0.3);
}

.login-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(255, 105, 180, 0.4);
}

.login-btn:active {
  transform: translateY(0);
}

.login-bg {
  width: 120px;
  margin-bottom: 16px;
}

.login-container {
  width: 90%;
  max-width: 400px;
  display:flex;
  flex-direction:column;
  align-items:center;
}

.kitty-logo{width:100px;margin-bottom:24px;animation:float 3s ease-in-out infinite;}
@keyframes float{0%,100%{transform:translateY(0);}50%{transform:translateY(-6px);}}
.login-title{font-size:32px;font-weight:700;margin-bottom:8px;color:#1d1d1f;}
.login-sub{font-size:14px;color:#666;margin-bottom:24px;}
.password-wrapper{position:relative;width:100%;}
.pwd-input{padding-right:48px;}
.eye-btn{position:absolute;right:16px;top:50%;transform:translateY(-50%);cursor:pointer;font-size:18px;}
.login-input{width:100%;padding:14px 20px;margin-bottom:16px;border:1px solid rgba(0,0,0,0.1);border-radius:12px;font-size:16px;background:rgba(255,255,255,0.9);} 
.login-btn{width:100%;padding:14px 0;border:none;border-radius:24px;background:linear-gradient(135deg,#eb93bf 0%,#e6378e 100%);color:#fff;font-size:18px;font-weight:600;box-shadow:0 4px 12px rgba(165, 195, 226, 0.3);}

.logout-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  margin-left: auto;
  transition: opacity 0.2s;
}

.logout-btn:hover {
  opacity: 0.7;
}

.logout-btn svg {
  stroke: #ff69b4;
  width: 16px !important;
  height: 16px !important;
}

/* cute logout button */
.logout-btn{--button_radius:0.75em;--button_color:#ffe4f3;--button_outline_color:#ff69b4;background:var(--button_outline_color);border:none;border-radius:var(--button_radius);cursor:pointer;padding:0;margin-left:auto;display:inline-block}
.logout-btn .button_top{display:flex;align-items:center;justify-content:center;box-sizing:border-box;border:2px solid var(--button_outline_color);border-radius:var(--button_radius);padding:0.3em 0.5em;background:var(--button_color);color:var(--button_outline_color);transform:translateY(-0.2em);transition:transform .1s ease}
.logout-btn:hover .button_top{transform:translateY(-0.33em)}
.logout-btn:active .button_top{transform:translateY(0)}
.logout-btn svg{stroke:var(--button_outline_color);width:16px;height:16px}
</style> 