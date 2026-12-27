package main

import (
	"fmt"

	"github.com/confluentinc/confluent-kafka-go/v2/kafka"
)

func initializeProducer() (p *kafka.Producer) {
	producer, err := kafka.NewProducer(&kafka.ConfigMap{
		"bootstrap.servers": "localhost:9092",
	})
	if err != nil {
		panic("Could not connect to producer")
	}
	return producer
}

func main() {
	topic := "test-topic"
	publisher := initializeProducer()

	done := make(chan struct{})
	go func() {
		defer close(done)
		for e := range publisher.Events() {
			switch ev := e.(type) {
			case *kafka.Message:
				if ev.TopicPartition.Error != nil {
					fmt.Printf("failed: %v\n", ev.TopicPartition.Error)
				} else {
					fmt.Printf("delivered: %v\n", ev.TopicPartition)
				}
			case kafka.Error:
				fmt.Printf("kafka error: %v\n", ev)
			}
		}
	}()

	for i := 0; i < 10; i++ {
		msg := &kafka.Message{
			TopicPartition: kafka.TopicPartition{Topic: &topic, Partition: kafka.PartitionAny},
			Key:            []byte(fmt.Sprintf("key-%d", i)),
			Value:          []byte(fmt.Sprintf("value-%d", i)),
		}
		if err := publisher.Produce(msg, nil); err != nil {
			fmt.Printf("produce error: %v\n", err)
		}
	}

	if left := publisher.Flush(15 * 1000); left > 0 {
		fmt.Printf("%d messages unsent\n", left)
	}
	publisher.Close()
	<-done
}
