package main

import (
	"fmt"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/confluentinc/confluent-kafka-go/v2/kafka"
)

func main() {
	consumer, err := kafka.NewConsumer(&kafka.ConfigMap{
		"bootstrap.servers": "localhost:9092",
		"group.id":          "message-replay",
		"auto.offset.reset": "earliest",
	})
	if err != nil {
		panic(err)
	}
	defer consumer.Close()

	if err := consumer.SubscribeTopics([]string{"test-topic"}, nil); err != nil {
		panic(err)
	}

	webhookURL := os.Getenv("WEBHOOK_URL")
	if webhookURL == "" {
		webhookURL = "http://localhost:8081/webhook"
	}
	client := &http.Client{Timeout: 5 * time.Second}

	sigs := make(chan os.Signal, 1)
	signal.Notify(sigs, syscall.SIGINT, syscall.SIGTERM)

	for {
		select {
		case <-sigs:
			return
		default:
			ev := consumer.Poll(500)
			switch e := ev.(type) {
			case *kafka.Message:
				if err := deliver(client, webhookURL, e); err != nil {
					fmt.Printf("%v webhook failed: %v\n", e.TopicPartition, err)
					continue
				}
				fmt.Printf("%v forwarded\n", e.TopicPartition)
			case kafka.Error:
				fmt.Printf("kafka error: %v\n", e)
			}
		}
	}
}
