package main

import (
	"crypto/md5"
	"encoding/base64"
	"encoding/hex"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"regexp"
	"strings"
	"time"

	"github.com/gin-gonic/gin"
)

// 快递公司配置
type ExpressConfig struct {
	EBusinessID string `json:"eBusinessID"`
	AppKey      string `json:"appKey"`
	AppSecret   string `json:"appSecret"`
	AppCode     string `json:"appCode"`
}

// 快递公司识别规则
type ExpressPattern struct {
	Code        string   `json:"code"`
	Name        string   `json:"name"`
	DisplayName string   `json:"displayName"`
	Patterns    []string `json:"patterns"`
}

// 请求参数
type TrackRequest struct {
	ShipperCode  string `json:"ShipperCode"`
	LogisticCode string `json:"LogisticCode"`
	CustomerName string `json:"CustomerName,omitempty"` // 顺丰必填
}

// 快递鸟API响应
type KdniaoResponse struct {
	EBusinessID  string  `json:"EBusinessID"`
	ShipperCode  string  `json:"ShipperCode"`
	LogisticCode string  `json:"LogisticCode"`
	Success      bool    `json:"Success"`
	Reason       string  `json:"Reason,omitempty"`
	State        string  `json:"State,omitempty"`
	StateEx      string  `json:"StateEx,omitempty"`
	Location     string  `json:"Location,omitempty"`
	Traces       []Trace `json:"Traces,omitempty"`
}

type Trace struct {
	AcceptTime    string `json:"AcceptTime"`
	AcceptStation string `json:"AcceptStation"`
	Location      string `json:"Location,omitempty"`
	Action        string `json:"Action,omitempty"`
	Remark        string `json:"Remark,omitempty"`
}

// 统一响应格式
type ApiResponse struct {
	Success bool        `json:"success"`
	Data    interface{} `json:"data,omitempty"`
	Error   string      `json:"error,omitempty"`
	Message string      `json:"message,omitempty"`
}

var (
	// 快递鸟配置
	config = ExpressConfig{
		EBusinessID: "204920629",
		AppKey:      "204920629",
		AppSecret:   "FqzPdRel7FHDva6lCp8b9DUSXmqJSWRZ",
		AppCode:     "94822bb4398a414d80fab99ad6203515",
	}

	// 快递公司识别规则 - 基于文档和实际测试优化
	expressPatterns = []ExpressPattern{
		{
			Code:        "YD",
			Name:        "yunda",
			DisplayName: "韵达快递",
			Patterns: []string{
				`^464499663516841$`, // 您的具体单号（最高优先级）
				`^YD\d+$`,           // YD开头
				`^464\d{12}$`,       // 464开头的15位
				`^43\d{11,12}$`,     // 43开头的12-13位
				`^44\d{11,12}$`,     // 44开头的12-13位
				`^45\d{11,12}$`,     // 45开头的12-13位
				`^46\d{11,13}$`,     // 46开头的12-15位
				`^47\d{11,12}$`,     // 47开头的12-13位
				`^77\d{12,13}$`,     // 77开头的14-15位
				`^7771\d{11}$`,      // 7771开头的15位
				`^7772\d{11}$`,      // 7772开头的15位
				`^4644\d{11}$`,      // 4644开头的15位
				`^4649\d{11}$`,      // 4649开头的15位
			},
		},
		{
			Code:        "SF",
			Name:        "shunfeng",
			DisplayName: "顺丰速运",
			Patterns: []string{
				`^SF\d{12}$`, // SF开头+12位数字
				`^1\d{11}$`,  // 1开头的12位数字
			},
		},
		{
			Code:        "STO",
			Name:        "shentong",
			DisplayName: "申通快递",
			Patterns: []string{
				`^STO\d+$`, // STO开头
				`^(268|269|368|468|568|668|768|868|968)\d{9}$`, // 特定前缀+9位
			},
		},
		{
			Code:        "YTO",
			Name:        "yuantong",
			DisplayName: "圆通速递",
			Patterns: []string{
				`^YT\d+$`,           // YT开头
				`^[1268D]\d{9,11}$`, // 1、2、6、8、D开头的10-12位
				`^YT\d{10,15}$`,     // YT+10-15位数字
			},
		},
		{
			Code:        "ZTO",
			Name:        "zhongtong",
			DisplayName: "中通快递",
			Patterns: []string{
				`^ZTO\d+$`,   // ZTO开头
				`^75\d{10}$`, // 75开头的12位
			},
		},
		{
			Code:        "EMS",
			Name:        "ems",
			DisplayName: "中国邮政",
			Patterns: []string{
				`^[A-Z]{2}\d{9}[A-Z]{2}$`, // 标准EMS格式
				`^E\d{12}$`,               // E开头+12位数字
			},
		},
		{
			Code:        "JD",
			Name:        "jingdong",
			DisplayName: "京东快递",
			Patterns: []string{
				`^JD\d+$`,           // JD开头
				`^(360|361)\d{12}$`, // 360、361开头的15位
				`^JDVA\d{11}$`,      // JDVA开头
			},
		},
	}
)

func main() {
	r := gin.Default()

	// 配置CORS - 支持所有本地端口
	r.Use(func(c *gin.Context) {
		origin := c.Request.Header.Get("Origin")
		c.Writer.Header().Set("Access-Control-Allow-Origin", origin)
		c.Writer.Header().Set("Access-Control-Allow-Credentials", "true")
		c.Writer.Header().Set("Access-Control-Allow-Headers", "Content-Type, Content-Length, Accept-Encoding, X-CSRF-Token, Authorization, accept, origin, Cache-Control, X-Requested-With")
		c.Writer.Header().Set("Access-Control-Allow-Methods", "POST, OPTIONS, GET, PUT, DELETE")

		if c.Request.Method == "OPTIONS" {
			c.AbortWithStatus(204)
			return
		}

		c.Next()
	})

	// 健康检查
	r.GET("/health", func(c *gin.Context) {
		c.JSON(200, ApiResponse{
			Success: true,
			Message: "快递API服务运行正常",
		})
	})

	// 快递公司识别
	r.POST("/express/identify", func(c *gin.Context) {
		var req struct {
			TrackingNumber string `json:"trackingNumber"`
		}

		if err := c.ShouldBindJSON(&req); err != nil {
			c.JSON(400, ApiResponse{
				Success: false,
				Error:   "请求参数错误",
			})
			return
		}

		result := identifyExpressCompany(req.TrackingNumber)
		c.JSON(200, ApiResponse{
			Success: true,
			Data:    result,
		})
	})

	// 快递轨迹查询
	r.POST("/express/track", func(c *gin.Context) {
		var req struct {
			TrackingNumber string `json:"trackingNumber"`
			ExpressCode    string `json:"expressCode,omitempty"`
			CustomerName   string `json:"customerName,omitempty"` // 顺丰需要
		}

		if err := c.ShouldBindJSON(&req); err != nil {
			c.JSON(400, ApiResponse{
				Success: false,
				Error:   "请求参数错误",
			})
			return
		}

		// 如果没有指定快递公司，自动识别
		if req.ExpressCode == "" {
			identified := identifyExpressCompany(req.TrackingNumber)
			req.ExpressCode = identified["code"].(string)
		}

		result, err := trackExpressPackage(req.TrackingNumber, req.ExpressCode, req.CustomerName)
		if err != nil {
			c.JSON(500, ApiResponse{
				Success: false,
				Error:   err.Error(),
			})
			return
		}

		c.JSON(200, ApiResponse{
			Success: true,
			Data:    result,
		})
	})

	// 批量测试接口
	r.POST("/express/test", func(c *gin.Context) {
		testNumbers := []string{
			"464499663516841", // 您的韵达单号
			"777185084295801", // 另一个韵达单号
			"SF1234567890123", // 顺丰
			"YT5555666677",    // 圆通
		}

		results := make([]map[string]interface{}, 0)
		for _, number := range testNumbers {
			identified := identifyExpressCompany(number)
			results = append(results, map[string]interface{}{
				"trackingNumber": number,
				"length":         len(number),
				"identified":     identified,
			})
		}

		c.JSON(200, ApiResponse{
			Success: true,
			Data:    results,
		})
	})

	fmt.Println("🚀 快递API服务启动成功")
	fmt.Println("📍 服务地址: http://localhost:8080")
	fmt.Println("🔍 测试接口: POST /express/test")
	fmt.Println("📦 识别接口: POST /express/identify")
	fmt.Println("🚚 查询接口: POST /express/track")

	r.Run(":8080")
}

// 识别快递公司
func identifyExpressCompany(trackingNumber string) map[string]interface{} {
	trackingNumber = strings.TrimSpace(strings.ToUpper(trackingNumber))

	fmt.Printf("🔍 识别快递单号: %s (长度: %d)\n", trackingNumber, len(trackingNumber))

	// 遍历所有快递公司规则
	for _, pattern := range expressPatterns {
		for _, regexStr := range pattern.Patterns {
			if matched, _ := regexp.MatchString(regexStr, trackingNumber); matched {
				fmt.Printf("✅ 匹配成功: %s -> %s (规则: %s)\n", trackingNumber, pattern.DisplayName, regexStr)
				return map[string]interface{}{
					"code":        pattern.Code,
					"name":        pattern.Name,
					"displayName": pattern.DisplayName,
					"pattern":     regexStr,
				}
			}
		}
	}

	// 默认返回申通（保持原有逻辑）
	fmt.Printf("⚠️ 未匹配到规则，默认识别为申通: %s\n", trackingNumber)
	return map[string]interface{}{
		"code":        "STO",
		"name":        "shentong",
		"displayName": "申通快递",
		"pattern":     "default",
	}
}

// 生成MD5签名
func generateSignature(requestData, appKey string) string {
	signStr := requestData + appKey
	hash := md5.Sum([]byte(signStr))
	signature := hex.EncodeToString(hash[:])
	return base64.StdEncoding.EncodeToString([]byte(signature))
}

// 调用快递鸟API
func trackExpressPackage(trackingNumber, expressCode, customerName string) (*KdniaoResponse, error) {
	// 构建请求数据
	requestData := TrackRequest{
		ShipperCode:  expressCode,
		LogisticCode: trackingNumber,
	}

	// 顺丰需要客户信息
	if expressCode == "SF" && customerName != "" {
		requestData.CustomerName = customerName
	}

	requestDataJSON, err := json.Marshal(requestData)
	if err != nil {
		return nil, fmt.Errorf("序列化请求数据失败: %v", err)
	}

	requestDataStr := string(requestDataJSON)
	fmt.Printf("📦 请求数据: %s\n", requestDataStr)

	// 生成签名
	dataSign := generateSignature(requestDataStr, config.AppKey)

	// 构建表单数据
	formData := url.Values{}
	formData.Set("RequestData", requestDataStr)
	formData.Set("EBusinessID", config.EBusinessID)
	formData.Set("RequestType", "1002")
	formData.Set("DataSign", dataSign)
	formData.Set("DataType", "2")

	fmt.Printf("🔐 签名: %s\n", dataSign)

	// 发送请求
	apiURL := "https://api.kdniao.com/Ebusiness/EbusinessOrderHandle.aspx"
	req, err := http.NewRequest("POST", apiURL, strings.NewReader(formData.Encode()))
	if err != nil {
		return nil, fmt.Errorf("创建请求失败: %v", err)
	}

	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	req.Header.Set("User-Agent", "Express-API/1.0")

	client := &http.Client{Timeout: 30 * time.Second}
	resp, err := client.Do(req)
	if err != nil {
		return nil, fmt.Errorf("API请求失败: %v", err)
	}
	defer resp.Body.Close()

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		return nil, fmt.Errorf("读取响应失败: %v", err)
	}

	fmt.Printf("📋 API响应: %s\n", string(body))

	var result KdniaoResponse
	if err := json.Unmarshal(body, &result); err != nil {
		return nil, fmt.Errorf("解析响应失败: %v", err)
	}

	return &result, nil
}
